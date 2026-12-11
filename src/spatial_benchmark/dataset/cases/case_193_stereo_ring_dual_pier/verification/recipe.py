"""Bind three native camera packets and prove both one-sided completions."""

from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_193_stereo_ring_dual_pier.layout import (
    CASE_ID,
    CORE,
    RULER_PIER,
    UNIT,
    answer,
    held_image,
)
from spatial_benchmark.verification.evidence.optical.bounds import Band, least
from spatial_benchmark.verification.evidence.optical.certificates import (
    check_layout,
    finite_verdict_lines,
    labels,
    theorem,
    with_bounds,
)
from spatial_benchmark.verification.evidence.optical.pixels import (
    Mask,
    axis_at,
    center,
    hue,
    rgb,
)
from spatial_benchmark.verification.recipe import Recipe

CASES = dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True))
PIXELS = 3
Mark = tuple[Fraction, Fraction]
Marks = dict[str, Mark]


def orange(im: np.ndarray) -> np.ndarray:
    r, g, b = im.transpose(2, 0, 1)
    return (r > g + 57) & (g > b + 37)


def pigment(name: str) -> Mask:
    standard = hue(name)

    def teal(im: np.ndarray) -> np.ndarray:
        return standard(im) & (im[:, :, 1] > im[:, :, 2] - 12)

    def rust(im: np.ndarray) -> np.ndarray:
        return standard(im) & (im[:, :, 1] < im[:, :, 2] + 65)

    return {"teal": teal, "rust": rust}.get(name, standard)


def read_marks(
    root: Path, shots: list[Record], hints: dict[str, Record]
) -> list[Marks]:
    pane = {"reg0": hue("blue"), "reg1": hue("amber"), "ring": orange}
    plan = CASES | {
        "x0": "blue",
        "x1": "amber",
        "y0": "blue",
        "y1": "amber",
        "lo": "teal",
        "hi": "rust",
        "front": "blue",
        "back": "amber",
        "left": "teal",
        "right": "rust",
    }
    roles = (pane, pane, {k: pigment(c) for k, c in plan.items()})
    out = []
    for shot, record in zip(shots, roles, strict=True):
        im = rgb(root / shot["path"])
        marks = hints[shot["sha256"]]
        out.append(
            {
                k: center(im, marks[k], (46, 46) if k == "ring" else (24, 24), mask)
                for k, mask in record.items()
            }
        )
    return out


def project_ordinate(
    start: Band, eyes: tuple[Band, Band], bearing: tuple[Band, Band], face: Band
) -> Band:
    # The registered pinhole interpolation is ratio-affine in each measurement
    # while the remaining ones are held fixed. The denominator stays positive
    # under the source bounds, so evaluating vertices gives the full enclosure.
    samples = []
    for y_l, y_r, q_l, q_r, eye, x_f in product(
        *((v.lo, v.hi) for v in (*eyes, *bearing, start, face))
    ):
        pane_read = q_l + (eye - y_l) * (q_r - q_l) / (y_r - y_l)
        samples.append(eye + x_f * (pane_read - eye) / 4)
    return Band(min(samples), max(samples))


def measure(
    root: Path, shots: list[Record], hints: dict[str, Record]
) -> tuple[Record, dict[str, Band]]:
    left, right, plan = read_marks(root, shots, hints)
    q = tuple(
        axis_at(p["ring"][0], p["reg0"][0], p["reg1"][0], *limits, PIXELS)
        for p, limits in zip((left, right), RULER_PIER, strict=True)
    )

    def axis(k: str, coordinate: str) -> Band:
        dim = "yx".index(coordinate)
        bounds = (0, 4) if coordinate == "x" else (-4, 5)
        return axis_at(
            plan[k][dim],
            plan[coordinate + "0"][dim],
            plan[coordinate + "1"][dim],
            *bounds,
            PIXELS,
        )

    eyes = (axis("left", "y"), axis("right", "y"))
    if eyes[0].hi >= eyes[1].lo:
        raise ValueError(
            "The plan does not resolve two distinct, ordered pier laterals."
        )
    fore, aft = (axis(k, "x") for k in ("front", "back"))
    lo, hi = (axis(k, "y") for k in ("lo", "hi"))
    positions = {c: axis(c, "y") for c in CASES}
    regions = {}
    option = {}
    for c, eye in positions.items():
        minmax = [project_ordinate(eye, eyes, q, x_f) for x_f in (fore, aft)]
        regions[c] = [v.values() for v in minmax]
        option[c] = least(*(v - lo for v in minmax), *(hi - v for v in minmax))

    # Report the reconstructed state as well as the correlated aperture calculation.
    difference = eyes[1] - eyes[0]
    distance = Band.around(4) * difference / (difference + q[0] - q[1])
    location = eyes[0] + distance * (q[0] - eyes[0]) / Band.around(4)
    observed = {
        "piers": [v.values() for v in eyes],
        "pane_laterals": [v.values() for v in q],
        "portal_faces": [fore.values(), aft.values()],
        "jambs": [lo.values(), hi.values()],
        "positions": {c: v.values() for c, v in positions.items()},
        "door_intercepts": regions,
        "reconstructed_approximate_depth": distance.values(),
        "reconstructed_approximate_lateral": location.values(),
        "pixel_allowance": PIXELS,
    }
    return observed, option


def check_primary_bounds(world: Record, observed: Record) -> None:
    def verify(values: list[int | Fraction], intervals: list[list[float]]) -> None:
        for coordinate, (lo, hi) in zip(values, intervals, strict=True):
            if not lo <= coordinate / UNIT <= hi:
                raise ValueError(
                    f"Measured original band {lo, hi} excludes physical coordinate {coordinate / UNIT}."
                )

    depth, y, _ = world["ring"]
    pane = world["glass_x"]
    q = [p + Fraction(pane, depth) * (y - p) for p in world["high_y"]]
    verify(q, observed["pane_laterals"])
    for key, field in (
        ("high_y", "piers"),
        ("portal_x", "portal_faces"),
        ("portal_y", "jambs"),
    ):
        verify(world[key], observed[field])
    verify(world["low_y"], list(observed["positions"].values()))


def right_capture_records(root: Path, world: Record) -> list[Record]:
    records = {c["view"]: c for c in world["captures"] if c["variant"] == "base"}
    result = []
    for role in CORE:
        mark = records[role + 10]
        path = held_image(role)
        if (
            sha((root / path).read_bytes()) != mark["sha256"]
            or mark["findings"]["population"] != "right"
        ):
            raise ValueError(
                "The held-out control image no longer matches its native capture receipt."
            )
        result.append({"view": role, "path": path.as_posix(), "sha256": mark["sha256"]})
    return result


def source(root: Path, layout: Record, world: Record) -> Record:
    hints = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        path: Path, shots: list[Record], _layout: Record
    ) -> tuple[Record, dict[str, Band]]:
        return measure(path, shots, hints)

    data = with_bounds(root, layout, world, read, UNIT)
    control = right_capture_records(root, world)
    observations, bounds = measure(root, control, hints)
    bands = {key: b.outward(UNIT) for key, b in bounds.items()}
    if any(lo <= 0 <= hi for lo, hi in bands.values()):
        raise ValueError(f"Held-out source interval unresolved: {bands}.")
    right_result = "".join(c for c, (lo, _) in bands.items() if lo > 0)
    data["right"] = {
        "answer": right_result,
        "observations": observations,
        "option_bounds": bands,
        "scale": UNIT,
        "hashes": [shot["sha256"] for shot in control],
    }
    for name, evidence in data.items():
        model = world["worlds"][name]
        check_primary_bounds(model, evidence["observations"])
        if answer(model) != evidence["answer"]:
            raise ValueError(f"Original bounds and world disagree at {name}.")
    return data


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open DualPier"]
    for name, w in layout["worlds"].items():
        fields = ", ".join(
            str(w[k])
            for k in (
                "high_y",
                "low_y",
                "glass_x",
                "portal_x",
                "portal_y",
                "lens_z",
                "screen_height",
                "ring",
            )
        )
        term = f"{CASE_ID}_{name}_world"
        lines.extend(
            (
                f"def {term} : Layout := ⟨{fields}⟩",
                theorem(
                    f"target_from_two_nonparallel_rays_{name}", f"reconstruction {term}"
                ),
                theorem(f"high_rays_clear_low_wall_{name}", f"verticalScope {term}"),
            )
        )
    a, b, r = (f"{CASE_ID}_{name}_world" for name in ("base", "twin", "right"))
    for role, other in ((0, b), (1, r)):
        lines.append(
            theorem(
                f"omitting_pier_{1 - role}_permits_different_key",
                f"sameBearing {a} {other} {role} ∧ decisionSet {a} ≠ decisionSet {other}",
            )
        )
    return lines + finite_verdict_lines(
        CASE_ID,
        "margin",
        answers | {"right": answer(layout["worlds"]["right"])},
        evidence,
    )


RECIPE = Recipe(
    CASE_ID,
    CASE_ID,
    source,
    proofs,
    check_layout,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
