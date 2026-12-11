"""Survey target ray intersection and comparison to the striped reference socket."""

from fractions import Fraction as Q
from pathlib import Path
from itertools import product

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.recipe import Recipe
from spatial_benchmark.dataset.cases.case_083_moving_light_survey.layout import (
    QUERY,
    RECEIVER_X,
)
from spatial_benchmark.verification.evidence.optical.bounds import Band
from spatial_benchmark.verification.evidence.optical.certificates import (
    check_layout,
    finite_verdict_lines,
    labels,
    theorem,
    with_bounds,
)
from spatial_benchmark.verification.evidence.optical.pixels import (
    axis_at,
    center,
    hue,
    rgb,
)

PREFIX = "moving_light"
PHOTO_PAD = 2
UNIT_SQUARED = 1_000_000


def source(root: Path, layout: Record, world: Record) -> Record:
    capture_by_hash = {c["sha256"]: c["findings"] for c in world["captures"]}

    def read(
        path: Path, photos: list[Record], scene: Record
    ) -> tuple[Record, dict[str, Band]]:
        observations = {}
        for photo in photos:
            role = photo["view"]
            mat = rgb(path / photo["path"])
            hints = capture_by_hash[photo["sha256"]]["marks_px"]
            points = {
                key: center(mat, hints[key], (26, 24), hue(color))
                for key, color in (("low", "blue"), ("high", "amber"))
            }
            if role == 1:
                for key in ("teal", "rust"):
                    points[key] = center(mat, hints[key], (20, 21), hue(key))
            elif role in (2, 3):
                key = "teal" if role == 2 else "rust"
                points["key"] = center(mat, hints["key"], (22, 22), hue(key))
                points["shadow"] = center(mat, hints["shadow"], (84, 16), hue("dark"))
            elif role == 4:
                for key, color in zip(
                    "ABCDS", ("teal", "rust", "purple", "amber", "cream"), strict=True
                ):
                    points[key] = center(mat, hints[key], (23, 24), hue(color))
            observations[role] = points

        def metric(
            role: int, key: str, axis: int, a: int, b: int, extra: int = 0
        ) -> Band:
            pts = observations[role]
            return axis_at(
                pts[key][axis],
                pts["low"][axis],
                pts["high"][axis],
                a,
                b,
                PHOTO_PAD,
                target_extra=extra,
            )

        lamps = [metric(1, key, 1, -4, 4) for key in ("teal", "rust")]
        ghosts = [metric(view, "shadow", 0, -4, 4, 2) for view in (2, 3)]
        if (lamps[1] - lamps[0] + ghosts[0] - ghosts[1]).lo <= 0:
            raise ValueError(
                "The two shadow rays need a strictly positive intersection run."
            )
        intersections = []
        for l1, l2, q1, q2 in product(*[(m.lo, m.hi) for m in [*lamps, *ghosts]]):
            fraction = (l2 - l1) / (l2 - l1 + q1 - q2)
            intersections.append((fraction * RECEIVER_X, l1 + (q1 - l1) * fraction))
        x, y = (Band(min(v), max(v)) for v in zip(*intersections, strict=True))
        positions = {
            key: (metric(4, key, 0, 0, 12), metric(4, key, 1, -4, 4)) for key in "ABCDS"
        }

        def at(px: Q, py: Q, socket: tuple[Band, Band]) -> Band:
            sx, sy = socket
            return (sx - Band.around(px)).square() + (sy - Band.around(py)).square()

        # For fixed sockets, the difference of squared distances is affine in
        # the recovered point and linear-fractional in each shadow or lamp.
        # Hence both extrema over those inputs occur at one of these corners.
        # The separate clipped squared distances then bound socket uncertainty.
        bands = {}
        for key in "ABCD":
            margins = [
                at(px, py, positions["S"]) - at(px, py, positions[key])
                for px, py in intersections
            ]
            bands[key] = Band(min(b.lo for b in margins), max(b.hi for b in margins))
        return {
            "pixel_allowance": PHOTO_PAD,
            "shadow_extra_pixels": 2,
            "lamp_transverse": [p.values() for p in lamps],
            "wall_shadow_centers": [p.values() for p in ghosts],
            "finial_region": [x.values(), y.values()],
            "points_px": {
                str(role): {key: [float(x), float(y)] for key, (x, y) in pts.items()}
                for role, pts in observations.items()
            },
        }, bands

    return with_bounds(root, layout, world, read, UNIT_SQUARED)


def shadow(world: Record, index: int) -> Q:
    lamp = Q(str(world["lamp_y"][index]))
    px, py = (Q(str(v)) for v in world["finial"])
    return lamp + (py - lamp) * RECEIVER_X / px


def world_term(world: Record) -> str:
    def scaled(value: Q | int | float) -> str:
        return str(round(Q(str(value)) * 1000))

    lights = ", ".join(scaled(v) for v in world["lamp_y"])
    ghosts = ", ".join(scaled(shadow(world, index)) for index in range(2))
    sockets = ", ".join(f"({scaled(x)}, {scaled(y)})" for x, y in world["sockets"])
    return f"⟨12000, {lights}, {ghosts}, [{sockets}]⟩"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    worlds = layout["worlds"]
    terms = ["open MovingLight"]
    names = {name: f"{PREFIX}_{name}_world" for name in worlds}
    for name, world in worlds.items():
        terms.append(f"def {names[name]} : Survey := {world_term(world)}")
    for name, idx in (("twin", 1), ("omit_rust", 0)):
        control = names[name]
        base = names["base"]
        unchanged = "rearShadow" if idx else "frontShadow"
        # The rust-removed finial has a rational transverse coordinate. The
        # thousand-unit shadow encoder encloses its nominal equality at 1 unit.
        terms.append(
            theorem(
                f"{PREFIX}_{name}_retains_shadow",
                f"Int.natAbs ({control}.{unchanged} - {base}.{unchanged}) ≤ 1",
            )
        )
    for name in ("twin", "omit_rail", "omit_rust", "omit_floor"):
        terms.append(
            theorem(
                f"{PREFIX}_{name}_alternative",
                f"decisionSet {names['base']} ≠ decisionSet {names[name]}",
            )
        )
    return terms + finite_verdict_lines(PREFIX, "margin", answers, evidence)


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    proofs,
    check_layout,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
