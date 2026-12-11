"""Read the two sling baselines, infer the apex and certify each transformed peg."""

from fractions import Fraction
from itertools import product
from math import ceil, floor, isqrt
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_chart import (
    Point,
    displacement_bands,
    find_centers,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_092_suspended_crate.layout import (
    CALIBRATION_MM,
    QUERY,
    SOURCE,
    geometry,
    measures,
)

PREFIX = "sling_crate"
LETTERS = "ABCD"
PIXEL_ERROR = 3
Band = tuple[int, int]
RationalBand = tuple[Fraction, Fraction]


def sum_band(a: Band, b: Band) -> Band:
    return a[0] + b[0], a[1] + b[1]


def sub(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def mul(a: Band, b: Band) -> Band:
    products = [x * y for x in a for y in b]
    return min(products), max(products)


def sq(a: Band) -> Band:
    lo, hi = sorted((a[0] ** 2, a[1] ** 2))
    return (0 if a[0] <= 0 <= a[1] else lo), hi


def quotient(a: Band, b: Band) -> Band:
    if b[0] <= 0:
        raise ValueError("The eye separation is indeterminate.")
    corners = [Fraction(x, y) for x in a for y in b]
    return floor(min(corners)), ceil(max(corners))


def double(a: Band) -> Band:
    return 2 * a[0], 2 * a[1]


def sqrt_band(a: Band) -> Band:
    if a[0] <= 0:
        raise ValueError("The positive sling branch is not resolved.")
    upper = isqrt(a[1])
    return isqrt(a[0]), upper + (upper * upper != a[1])


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or layout != rendered["authored_layout"]:
        raise ValueError("The crate eyes and suspension gauge do not match.")
    for name, world in layout["states"].items():
        hx, hz = world["apex"]
        if hz < world["balance"][1] or world["drop"] <= 0:
            raise ValueError("The free guide must hold the upper sling branch.")
        if world["balance"] != world["candidate_balance"][world["fitted_trim"]]:
            raise ValueError(f"The installed cartridge has the wrong datum in {name}.")
        for eye, length in zip(world["eyes"], world["sling_sq"], strict=True):
            if (hx - eye[0]) ** 2 + (hz - eye[1]) ** 2 != length:
                raise ValueError(f"A sling misses its fitted eye in {name}.")
    return [
        "Both straight slings reach the two uniquely matched crate eyes.",
        "The upper hook branch and the balance datum define the planar plumb direction.",
        "Only the selected trim cartridge contributes to the installed balance datum.",
        "The positive drop from hook to rail is an independently photographed scalar.",
    ]


def offsets(raw: dict[str, Point], end: str, start: str) -> tuple[Band, Band]:
    x, y = raw[end]
    ox, oy = raw[start]
    horizontal, vertical = displacement_bands(
        (x - ox, oy - y), raw, CALIBRATION_MM, mark_error=PIXEL_ERROR
    )
    return tuple(horizontal), tuple(vertical)


def apex_bounds(left: Band, right: Band, width: Band) -> tuple[Band, Band]:
    x = quotient(sum_band(sub(sq(left), sq(right)), sq(width)), double(width))
    return x, sqrt_band(sub(sq(left), sq(x)))


def subboxes(band: Band) -> tuple[Band, ...]:
    lo, hi = band
    step = max(1, ceil((hi - lo) / 4))
    if lo == hi:
        return (band,)
    return tuple((start, min(hi, start + step)) for start in range(lo, hi, step))


def project_bounds(
    ax: Band, az: Band, bx: Band, bz: Band, x: Band, z: Band, drop: Band
) -> tuple[Band, Band]:
    plumb_x, plumb_z = sub(ax, bx), sub(az, bz)
    if plumb_z[0] <= 0:
        raise ValueError("The admitted plumb direction must point upward.")
    # Factoring the vertical component also avoids treating the same axis
    # independently in both terms of the squared comparison.
    ratios = [Fraction(run, rise) for run in plumb_x for rise in plumb_z]
    slope = (min(ratios), max(ratios))
    dx, dz = sub(x, ax), sub(z, az)
    dot = sum_band(mul(plumb_x, dx), mul(plumb_z, dz))
    quotients = [value * factor for value in dx for factor in slope]
    normalized_dot = (dz[0] + min(quotients), dz[1] + max(quotients))
    slope_squares = [value**2 for value in slope]
    norm_band = (
        1 + (0 if slope[0] <= 0 <= slope[1] else min(slope_squares)),
        1 + max(slope_squares),
    )
    dot_squares = [value**2 for value in normalized_dot]
    margin_at_unit_z = (
        drop[0] ** 2 * norm_band[0] - max(dot_squares),
        drop[1] ** 2 * norm_band[1]
        - (0 if normalized_dot[0] <= 0 <= normalized_dot[1] else min(dot_squares)),
    )
    reserves = [height**2 * factor for height in plumb_z for factor in margin_at_unit_z]
    return dot, (floor(min(reserves)), ceil(max(reserves)))


def source(root: Path, layout: Record, rendered: Record) -> Record:
    available = {(r["variant"], r["view"]): r for r in rendered["captures"]}
    readings = {}
    for variant, images in original_images(root).items():
        if [entry["view"] for entry in images] != list(SOURCE):
            raise ValueError("The sling evidence roles and order are fixed.")
        raw = []
        for entry in images:
            row = available[variant, entry["view"]]
            path = root / entry["path"]
            if sha(path.read_bytes()) != row["sha256"] or row["projection"] != "ORTHO":
                raise ValueError(
                    "A measurement is not bound to its orthographic source frame."
                )
            raw.append(find_centers(path, row["marks"], 17))

        sling, crate, open_crate, wall, hatch = raw
        left, right = [offsets(sling, f"end{i}", f"start{i}")[0] for i in range(2)]
        eye_width, eye_step = offsets(crate, "eye1", "eye0")
        if max(abs(x) for x in eye_step) > 6:
            raise ValueError("The two fitted eyes must share their horizontal line.")
        open_width, _ = offsets(open_crate, "eye1", "eye0")
        if max(open_width[0], eye_width[0]) > min(open_width[1], eye_width[1]):
            raise ValueError(
                "The crate eye pair does not register across both surveys."
            )
        xpos, zpos = apex_bounds(left, right, eye_width)
        installed = [
            kind
            for kind in ("round", "square")
            if abs(hatch["trim_" + kind][0] - hatch["latch"][0]) < 10
        ]
        if (
            len(installed) != 1
            or installed[0] != layout["states"][variant]["fitted_trim"]
        ):
            raise ValueError("The fitted trim cartridge is not uniquely localized.")
        bx, bz = offsets(open_crate, "balance_" + installed[0], "eye0")
        drop = offsets(wall, "hook", "rail")[1]
        if drop[0] <= 0:
            raise ValueError("The wall rail must lie below the hook.")

        # Subdivide the three chosen measurement intervals together. This
        # preserves their relation in the two apex coordinates.
        apices = [
            apex_bounds(lo, hi, width)
            for lo, hi, width in product(
                subboxes(left), subboxes(right), subboxes(eye_width)
            )
        ]
        bands = []
        world = layout["states"][variant]
        for letter, tip in zip(LETTERS, world["tips"], strict=True):
            x, z = offsets(crate, letter, "eye0")
            results = [project_bounds(ax, az, bx, bz, x, z, drop) for ax, az in apices]
            dot = (
                min(item[0][0] for item in results),
                max(item[0][1] for item in results),
            )
            margin = (
                min(item[1][0] for item in results),
                max(item[1][1] for item in results),
            )
            exact = measures(
                tuple(world["apex"]), tuple(world["balance"]), tuple(tip), world["drop"]
            )
            if not all(
                lo <= v <= hi for v, (lo, hi) in zip(exact, (dot, margin), strict=True)
            ):
                raise ValueError(
                    f"The source bounds exclude the {letter} peg's world pose."
                )
            bands.append([list(dot), list(margin)])
        readings[variant] = {
            "bands": bands,
            "measured_sling_lengths_mm": [list(left), list(right)],
            "hook_relative_to_round_eye_mm": [list(xpos), list(zpos)],
            "wall_drop_mm": list(drop),
            "installed_trim": installed[0],
            "balance_relative_to_round_eye_mm": [list(bx), list(bz)],
            "centers": [
                {key: list(value) for key, value in row.items()} for row in raw
            ],
        }

    return {
        "variants": readings,
        "premises": "The feet of the two nonstretching taut slings match the differently shaped crate fittings. The guides allow planar tilt only. The positive hook-earth branch is observable from the hoisting setup, and the hook stays vertically above the balance mark keyed to the fitted trim cartridge. The 500 mm arms register ±3 px per mark with exact rational division before integer enclosure.",
    }


def pack(value: list | int) -> str:
    if isinstance(value, int):
        return str(value)
    return "⟨" + ", ".join(pack(part) for part in value) + "⟩"


def verdict(w: str, letter: str, answer: str) -> str:
    prop = f"outcome {w} .{letter.lower()}"
    return f"({prop})" if letter in answer else f"(¬ {prop})"


def proofs(layout: Record, _labels: dict[str, str], read: Record) -> list[str]:
    result = ["open SlingCrate"]
    for mode, state in layout["states"].items():
        prefix = f"{PREFIX}_{mode}"
        w = prefix + "_world"
        values = [state["apex"], state["balance"], state["drop"], *state["tips"]]
        result.append(f"def {w} : World := {pack(values)}")
        answer = state["answer"]
        result.append(
            theorem(prefix + "_gt", " ∧ ".join(verdict(w, x, answer) for x in LETTERS))
        )
        if mode not in read["variants"]:
            continue
        e = prefix + "_evidence"
        result.append(f"def {e} : Evidence := {pack(read['variants'][mode]['bands'])}")
        result.append(theorem(prefix + "_compatible", f"Admits {e} {w}"))
        result.append(
            theorem(
                prefix + "_inhabited",
                f"∃ w, Admits {e} w",
                f"⟨{w}, {prefix}_compatible⟩",
            )
        )
        checks = []
        for letter in LETTERS:
            tag = option_name(prefix, letter)
            result.append(
                theorem(
                    tag,
                    f"∀ w, Admits {e} w → {verdict('w', letter, answer)}",
                    f"by\n  intro w h\n  simp [outcome, peg]\n  simp [Admits, Compatible, InBand, {e}] at h\n  omega",
                )
            )
            checks.append(f"{tag} w h")
        result.append(
            theorem(
                prefix + "_source",
                f"∀ w, Admits {e} w → "
                + " ∧ ".join(verdict("w", letter, answer) for letter in LETTERS),
                "fun w h => ⟨" + ", ".join(checks) + "⟩",
            )
        )
    return result


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).parents[1] / "lean",
    multiple_select=True,
)
