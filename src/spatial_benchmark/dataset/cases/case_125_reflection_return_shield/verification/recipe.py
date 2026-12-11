"""Read the native fixtures and certify signed two-leg continuous visibility."""

from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_125_reflection_return_shield.layout import (
    CASE_ID,
    UNIT,
    WITNESSES,
    range_at,
)
from spatial_benchmark.verification.evidence.optical.bounds import Band, greatest, least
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
    Mask,
)
from spatial_benchmark.verification.recipe import Recipe

PAINT = dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True))
AXES = {"x0": "blue", "x1": "amber", "y0": "blue", "y1": "amber"}
MASK = AXES | {"front": "blue", "back": "amber", "lo": "teal", "hi": "rust"}
PIXEL_ALLOWANCE = 3
Mark = tuple[Fraction, Fraction]
Marks = dict[str, Mark]
Extents = tuple[Band, Band, Band, Band]


@dataclass(frozen=True)
class Optics:
    rail: Band
    mirror: Band
    tag_x: Band
    tag_y: Band
    mirror_y: tuple[Band, Band]
    sleeve: Extents
    shield: Extents

    def intercept(self, eye: Band, x: Band, *, outgoing: bool = False) -> Band:
        # When sampling the mirror itself, use one and the same uncertain plane for
        # the virtual image and intersection, instead of independently varying it.
        if x is self.mirror:
            values = [
                range_at(r, m, a, b, e, m, outgoing)
                for r, m, a, b, e in endpoints(
                    self.rail, self.mirror, self.tag_x, self.tag_y, eye
                )
            ]
        else:
            values = [
                range_at(r, m, a, b, e, p, outgoing)
                for r, m, a, b, e, p in endpoints(
                    self.rail, self.mirror, self.tag_x, self.tag_y, eye, x
                )
            ]
        return Band(min(values), max(values))

    def projected(self, eyes: tuple[Band, Band]) -> tuple[Band, ...]:
        mirror = self.trace(eyes, (self.mirror,), False)
        shoulder, support, lower, upper = self.sleeve
        sleeve = self.trace(eyes, (shoulder, support), False)
        front, back, lo, hi = self.shield
        near = self.trace(eyes, (front, back), False)
        returned = self.trace(eyes, (front, back), True)
        return (
            least(mirror[0] - self.mirror_y[0], self.mirror_y[1] - mirror[1]),
            outside(sleeve, lower, upper),
            outside(near, lo, hi),
            outside(returned, lo, hi),
        )

    def trace(
        self, eyes: tuple[Band, Band], depths: tuple[Band, ...], outgoing: bool
    ) -> tuple[Band, Band]:
        crossings = [
            self.intercept(eye, depth, outgoing=outgoing)
            for eye, depth in product(eyes, depths)
        ]
        return least(*crossings), greatest(*crossings)


def endpoints(*bands: Band) -> Iterator[tuple[Fraction, ...]]:
    return product(*((r.lo, r.hi) for r in bands))


def outside(span: tuple[Band, Band], lo: Band, hi: Band) -> Band:
    return greatest(lo - span[1], span[0] - hi)


def green(im: np.ndarray) -> np.ndarray:
    r, g, b = im.transpose(2, 0, 1)
    return (g > 175) & (g > r + 81) & (g > b + 71)


def marker_mask(name: str) -> Mask:
    base = hue(name)
    if name == "green":
        return green
    if name == "teal":

        def teal(im: np.ndarray) -> np.ndarray:
            return base(im) & (im[:, :, 1] >= im[:, :, 2] - 12)

        return teal
    if name == "rust":

        def rust(im: np.ndarray) -> np.ndarray:
            return base(im) & (im[:, :, 1] <= im[:, :, 2] + 62)

        return rust
    return base


def pin_center(im: np.ndarray, hint: list[float], color: Mask) -> Mark:
    # The walk endpoint stud sits on the thin continuation of its colored run.
    # Use the dense silhouette of the round stud to exclude that continuation.
    x, y = map(round, hint)
    x0, y0 = max(0, x - 30), max(0, y - 30)
    selected = color(im[y0 : y + 31, x0 : x + 31])
    widths = selected.sum(axis=0)
    heights = selected.sum(axis=1)
    cols = np.flatnonzero(widths >= 0.64 * widths.max())
    rows = np.flatnonzero(heights >= 0.64 * heights.max())
    if widths.max() < 10 or heights.max() < 10:
        raise ValueError(f"Mounted walk endpoint is not visible near {hint}.")
    return (
        Fraction(int(cols[0] + cols[-1]) + 2 * x0, 2),
        Fraction(int(rows[0] + rows[-1]) + 2 * y0, 2),
    )


def coordinate(
    p: Marks, key: str, axis: str, limits: tuple[int, int], *, rotated: bool = False
) -> Band:
    dim = "yx".index(axis) if rotated else "xy".index(axis)
    return axis_at(
        p[key][dim], p[axis + "0"][dim], p[axis + "1"][dim], *limits, PIXEL_ALLOWANCE
    )


def record_mask(p: Marks, x: tuple[int, int], y: tuple[int, int]) -> Extents:
    return (
        coordinate(p, "front", "x", x),
        coordinate(p, "back", "x", x),
        coordinate(p, "lo", "y", y),
        coordinate(p, "hi", "y", y),
    )


def compare_worlds(
    root: Path, photos: list[Record], hints: dict[str, Record]
) -> tuple[Record, dict[str, Band]]:
    walk_hues = {f"{c}{n}": col for c, col in PAINT.items() for n in (0, 1)}
    recipes = (
        AXES | walk_hues | {"rail": "purple"},
        AXES | {"pane0": "teal", "pane1": "rust", "paneX": "purple", "tag": "green"},
        MASK,
        MASK,
    )
    points = []
    for photo, recipe in zip(photos, recipes, strict=True):
        pixels = rgb(root / photo["path"])
        named = hints[photo["sha256"]]
        role = photo["view"]
        points.append(
            {
                k: pin_center(pixels, named[k], marker_mask(c))
                if role == 2 and k in walk_hues
                else center(
                    pixels,
                    named[k],
                    (23, 23) if role == 2 else (28, 28),
                    marker_mask(c),
                )
                for k, c in recipe.items()
            }
        )
    walk, pane, near, far = points
    decoded = Optics(
        coordinate(walk, "rail", "x", (-2, 2), rotated=True),
        coordinate(pane, "paneX", "x", (4, 9)),
        coordinate(pane, "tag", "x", (4, 9)),
        coordinate(pane, "tag", "y", (-3, 3)),
        (
            coordinate(pane, "pane0", "y", (-3, 3)),
            coordinate(pane, "pane1", "y", (-3, 3)),
        ),
        record_mask(near, (3, 5), (-1, 2)),
        record_mask(far, (6, 8), (-1, 4)),
    )
    # Ordering resolves the outgoing near-sleeve check physically. Its entire depth
    # runs only between the eye and tag, outside the true returned segment.
    sleeve_x = Band(
        min(v.lo for v in decoded.sleeve[:2]), max(v.hi for v in decoded.sleeve[:2])
    )
    shield_x = Band(
        min(v.lo for v in decoded.shield[:2]), max(v.hi for v in decoded.shield[:2])
    )
    chain = (decoded.rail, sleeve_x, decoded.tag_x, shield_x, decoded.mirror)
    for a, b in zip(chain, chain[1:]):
        if a.hi >= b.lo:
            raise ValueError(
                f"Actual blocker/leg ordering is unresolved: {a.values()} vs {b.values()}."
            )
    walks = {
        c: (
            coordinate(walk, c + "0", "y", (-4, 13), rotated=True),
            coordinate(walk, c + "1", "y", (-4, 13), rotated=True),
        )
        for c in PAINT
    }
    per_gate = {c: decoded.projected(w) for c, w in walks.items()}
    results = {c: least(*gates) for c, gates in per_gate.items()}
    names = (
        "within_mirror",
        "clear_incoming_sleeve",
        "clear_incoming_shield",
        "clear_outgoing_shield",
    )
    current = Fraction(WITNESSES[1], UNIT)
    witness = Band.around(current)
    c0, c1 = walks["C"]
    if not c0.hi < current < c1.lo:
        raise ValueError(
            "The registered C walk cannot guarantee occupation of the proposed interior witness."
        )
    p0, p1 = decoded.trace((witness, witness), decoded.shield[:2], True)
    shield_low, shield_high = decoded.shield[2:]
    witness_in = least(p0 - shield_low, shield_high - p1)
    c_ends = [least(*decoded.projected((p, p))) for p in (c0, c1)]
    shortcut = "".join(c for c, gates in per_gate.items() if least(*gates[:3]).lo > 0)
    if results["C"].hi < 0 and (
        min(x.lo for x in c_ends) <= 0 or witness_in.lo <= 0 or shortcut != "AC"
    ):
        raise ValueError("C does not support a robust endpoint/incident-only failure.")
    b_eye = Fraction("1.4")
    d_eye = Fraction("11.9")
    for key, at in (("B", b_eye), ("D", d_eye)):
        lo, hi = walks[key]
        if not lo.hi < at < hi.lo:
            raise ValueError(
                f"Walk {key} does not guarantee the recorded failure state."
            )
    sleeve_hit = decoded.trace((Band.around(b_eye),) * 2, decoded.sleeve[:2], False)
    b_margin = least(
        sleeve_hit[0] - decoded.sleeve[2], decoded.sleeve[3] - sleeve_hit[1]
    )
    d_bounce = decoded.intercept(Band.around(d_eye), decoded.mirror)
    d_margin = d_bounce - decoded.mirror_y[1]
    if min(b_margin.lo, d_margin.lo) <= 0:
        raise ValueError(
            "A concrete failure witness does not survive the original uncertainty."
        )
    obs = {
        "negative_witnesses": {
            "B": {"eye": float(b_eye), "incoming_sleeve_inside": b_margin.values()},
            "D": {"eye": float(d_eye), "past_mirror_end": d_margin.values()},
        },
        "walks": {c: [x.values() for x in w] for c, w in walks.items()},
        "eye_x": decoded.rail.values(),
        "tag": [decoded.tag_x.values(), decoded.tag_y.values()],
        "mirror_x": decoded.mirror.values(),
        "mirror_y": [x.values() for x in decoded.mirror_y],
        "sleeve_left_right_bottom_top": [x.values() for x in decoded.sleeve],
        "shield_left_right_bottom_top": [x.values() for x in decoded.shield],
        "by_component": {
            c: {name: b.values() for name, b in zip(names, gates, strict=True)}
            for c, gates in per_gate.items()
        },
        "C_endpoint_clearances": [b.values() for b in c_ends],
        "C_fixed_interior_example": {
            "y": float(current),
            "range_at_faces": [v.values() for v in (p0, p1)],
            "inside_margin": witness_in.values(),
        },
        "omit_outgoing_shield_verified_letters": shortcut,
        "pixel_allowance": PIXEL_ALLOWANCE,
    }
    return obs, results


def contains_authored_geometry(w: Record, observed: Record) -> None:
    measurements = (
        ([w["rail_x"]], [observed["eye_x"]]),
        ([w["mirror_x"]], [observed["mirror_x"]]),
        (w["mirror_y"], observed["mirror_y"]),
        (w["tag"], observed["tag"]),
        (w["sleeve"], observed["sleeve_left_right_bottom_top"]),
        (w["shield"], observed["shield_left_right_bottom_top"]),
        *zip(w["walks"], observed["walks"].values(), strict=True),
    )
    for exact, bounds in measurements:
        for authored, (lo, hi) in zip(exact, bounds, strict=True):
            if not lo <= authored / UNIT <= hi:
                raise ValueError(
                    f"Original pixel range {lo, hi} excludes authored coordinate {authored / UNIT}."
                )


def source(root: Path, layout: Record, world: Record) -> Record:
    hints = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        path: Path, photos: list[Record], _scene: Record
    ) -> tuple[Record, dict[str, Band]]:
        return compare_worlds(path, photos, hints)

    values = with_bounds(root, layout, world, read, UNIT)
    for variant, receipt in values.items():
        contains_authored_geometry(world["worlds"][variant], receipt["observations"])
    return values


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open ReturnShield"]
    for variant, w in layout["worlds"].items():
        args = ", ".join(
            str(w[k])
            for k in (
                "rail_x",
                "mirror_x",
                "mirror_y",
                "tag",
                "sleeve",
                "shield",
                "walks",
            )
        )
        name = f"{CASE_ID}_{variant}_world"
        lines.extend(
            (
                f"def {name} : Layout := ⟨{args}⟩",
                theorem(f"ordered_finite_faces_{variant}", f"ordered {name}"),
                theorem(
                    f"reflection_joins_physical_legs_{variant}",
                    f"joinsAtMirror {name} 6120",
                ),
            )
        )
    a, b = (f"{CASE_ID}_{v}_world" for v in ("base", "twin"))
    lines.extend(
        (
            theorem(
                "C_clear_at_both_ends",
                f"0 < endpointMargin {a} 2 false ∧ 0 < endpointMargin {a} 2 true",
            ),
            theorem("C_has_interrupted_return_ray", f"interiorReturnHit {a} 2 6120"),
            theorem("B_has_interrupted_incoming_ray", f"sleeveHit {a} 1 1400"),
            theorem("D_leaves_finite_mirror", f"beyondMirror {a} 3 11900"),
            theorem(
                "incoming_only_admits_C",
                f"incomingOnly {a} = [0,2] ∧ decisionSet {a} = [0]",
            ),
            theorem(
                "shift_only_fitted_shield_changes_key",
                f"decisionSet {a} ≠ decisionSet {b}",
            ),
        )
    )
    return lines + finite_verdict_lines(CASE_ID, "margin", answers, evidence)


RECIPE = Recipe(
    CASE_ID,
    CASE_ID,
    source,
    proofs,
    check_layout,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
