"""Bind observed grout and visible marks to exact hoist sweep certificates."""

from fractions import Fraction
from math import ceil, floor, isfinite
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_009_hoist_transfer.case import CASE
from spatial_benchmark.dataset.cases.case_009_hoist_transfer.layout import (
    ALTERNATES,
    FEATURES,
    MARKS_BY_VIEW,
    VISIBLE,
    verdict,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.evidence.floor_bounds import FloorBounds
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, point, theorem
from spatial_benchmark.verification.recipe import Recipe

Span = tuple[int, int]
BandBox = tuple[Span, Span]
TILE_UNITS = 1000
RAISED_MARK_ALLOWANCE = 0.025
JOINS = {"green": (1, 2, 3, 4), "amber": (4, 5), "violet": (4, 6)}


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or world["authored_layout"] != geometry:
        raise ValueError("The authored hoist layout and Blender world receipt differ.")
    if set(world["evaluated_states"]) != set(VARIANTS):
        raise ValueError("The renderer did not evaluate both selected world variants.")
    approved_clutter = (
        "West hand-tool case",
        "West tool case handle",
        "East parts bin",
        "South parts bin",
        "North service cart",
        "Folded kneeling pad",
        "Wrist strap",
        "Wall-side service ledger",
    )
    if not all(name.startswith(approved_clutter) for name in world["background_props"]):
        raise ValueError("An unexpected object entered the optional background props.")
    captures = {
        (capture["variant"], capture["view"]): capture["findings"]
        for capture in world["captures_inspected"]
    }
    for variant in VARIANTS:
        state = geometry["states"][variant]
        if world["evaluated_states"][variant] != state or world["answers"][
            variant
        ] != verdict(state):
            raise ValueError(
                "The surveyed, rendered and archived mechanism states differ."
            )
        for view, expected in VISIBLE.items():
            finding = captures[(variant, view)]
            if not finding["all_hardware_outside_frustum"] or set(
                finding["center_projections"]
            ) != set(expected):
                raise ValueError(
                    "A hidden mechanism element or required cue has incorrect framing."
                )
    return [
        "identical authored and evaluated millimetre planar mechanism states",
        "survey and pad centers checked against rendered placements",
        "bearing, rail, trolley and laser mount excluded by source-camera frusta",
        "variant answers checked by exact intended counterclockwise sector predicates",
        "separate background prop inventory with no change to the hoist state",
    ]


def limits(lo: float, hi: float, allowance: float) -> Span:
    return floor((lo - allowance) * TILE_UNITS), ceil((hi + allowance) * TILE_UNITS)


def inside(box: BandBox, coordinate: list[int]) -> bool:
    return all(
        lo <= value <= hi for (lo, hi), value in zip(box, coordinate, strict=True)
    )


def point_mark(row: Record, size: tuple[int, int]) -> tuple[list[float], float]:
    x, y = row["pixel"]
    radius = row["radius_px"]
    width, height = size
    if not (
        all(isfinite(value) for value in (x, y, radius))
        and 0 < radius <= 9
        and radius < x < width - radius
        and radius < y < height - radius
        and row["review"].strip()
    ):
        raise ValueError("A floor annotation has no bounded visible pixel feature.")
    return [x, y], radius


def match_join(
    variant: str, color: str, views: tuple[int, ...], boxes: dict[int, Record]
) -> None:
    for count in (2, 3):
        name = f"{color}_{count}"
        bounds = [boxes[view][name] for view in views]
        for axis in (0, 1):
            if max(b[axis][0] for b in bounds) > min(b[axis][1] for b in bounds):
                raise ValueError(
                    f"Variant {variant} does not register {name} across its images."
                )


def source(root: Path, geometry: Record, world: Record) -> Record:
    observations = read_json(root / "observations.json")
    bindings = observations["registration"]
    if any(
        bindings.get(color, {}).get("views") != list(views)
        or not bindings[color].get("review", "").strip()
        for color, views in JOINS.items()
    ):
        raise ValueError("The cross-view seam correspondences must all be present.")
    if not observations.get("floor_frame", "").strip():
        raise ValueError("The common floor frame needs visible reference landmarks.")
    originals = original_images(root)
    metrology = {}
    for variant, ordered in originals.items():
        rows = observations["frames"][variant]
        if [img["view"] for img in ordered] != list(VISIBLE) or len(rows) != len(
            ordered
        ):
            raise ValueError(
                "The six reviewed sources must stay in the original order."
            )
        coords: dict[str, BandBox] = {}
        frames = {}
        for image, row in zip(ordered, rows, strict=True):
            view = image["view"]
            if row["view"] != view or row["sha256"] != image["sha256"]:
                raise ValueError(
                    f"Pixel marks do not bind to variant {variant} camera {view}."
                )
            if set(row["features"]) != set(VISIBLE[view]):
                raise ValueError(
                    "Feature annotations must cover all visible source ties."
                )
            with Image.open(root / image["path"]) as rgb:
                size = rgb.size
            grid, errors = [], []
            for anchor in row["grout"]:
                px, radius = point_mark(anchor, size)
                xy = anchor["tile"]
                if any(type(coordinate) is not int for coordinate in xy):
                    raise ValueError(
                        "A marked grout crossing needs whole tile coordinates."
                    )
                grid.append([*px, *xy])
                errors.append(radius)
            if len(grid) < 6 or len({tuple(p[2:]) for p in grid}) != len(grid):
                raise ValueError(
                    "Each floor chart needs six separate, spread grout crossings."
                )
            fit = FloorBounds.fit(grid, errors)
            if fit.calibration_residual > 0.045:
                raise ValueError(
                    "The grout registration residual exceeds its visual uncertainty."
                )
            bands = {}
            for name, mark in row["features"].items():
                px, radius = point_mark(mark, size)
                allowance = RAISED_MARK_ALLOWANCE if not name.startswith("P") else 0.003
                # FloorBounds reports coordinates relative to the chart's grout centroid.
                bounds = tuple(
                    limits(lo + origin, hi + origin, allowance)
                    for (lo, hi), origin in zip(
                        fit.ground_band(px, radius), fit.tile_origin, strict=True
                    )
                )
                truth = geometry["states"][variant].get(
                    name, geometry["ties"].get(name)
                )
                if not inside(bounds, truth):
                    raise ValueError(
                        f"Measured {name} excludes the rendered center in {variant} view {view}."
                    )
                if any(hi - lo > 400 for lo, hi in bounds):
                    raise ValueError(
                        f"The original cannot localize {name} tightly enough in view {view}."
                    )
                bands[name] = bounds
                if name in MARKS_BY_VIEW[view]:
                    coords[name] = bounds
            frames[view] = bands
        for color, views in JOINS.items():
            match_join(variant, color, views, frames)
        metrology[variant] = {
            "marks": {
                key: [list(pair) for pair in bands] for key, bands in coords.items()
            },
            "frames": {
                str(key): {
                    name: [list(pair) for pair in bands]
                    for name, bands in values.items()
                }
                for key, values in frames.items()
            },
        }
    return observations | {
        "registered_metrology": metrology,
        "units": "one thousandth of a 0.5 m floor tile",
    }


def plus(a: Span, b: Span) -> Span:
    return a[0] + b[0], a[1] + b[1]


def minus(a: Span, b: Span) -> Span:
    return a[0] - b[1], a[1] - b[0]


def product(a: Span, b: Span) -> Span:
    corners = [x * y for x in a for y in b]
    return min(corners), max(corners)


def box_sub(a: BandBox, b: BandBox) -> BandBox:
    return minus(a[0], b[0]), minus(a[1], b[1])


def box_det(a: BandBox, b: BandBox) -> Span:
    return minus(product(a[0], b[1]), product(a[1], b[0]))


def box_norm(a: BandBox) -> Span:
    return plus(product(a[0], a[0]), product(a[1], a[1]))


def center_bound(bs: dict[str, BandBox]) -> BandBox:
    a = box_sub(bs["P3"], bs["P2"])
    b = box_sub(bs["P1"], bs["P2"])
    f = minus(box_norm(bs["P3"]), box_norm(bs["P2"]))
    g = minus(box_norm(bs["P1"]), box_norm(bs["P2"]))
    den = product((2, 2), box_det(a, b))
    if den[0] <= 0:
        raise ValueError(
            "The approved three laser positions did not resolve the pivot."
        )
    out = []
    for num in (
        minus(product(f, b[1]), product(a[1], g)),
        minus(product(a[0], g), product(f, b[0])),
    ):
        corners = [Fraction(n, d) for n in num for d in den]
        out.append((floor(min(corners)), ceil(max(corners))))
    return out[0], out[1]


def make_point_map(name: str, type_name: str, terms: dict[str, str]) -> str:
    parts = [f"def {name} : Mark → {type_name}"]
    parts.extend(f"  | .{k.lower()} => {terms[k]}" for k in FEATURES)
    return "\n".join(parts)


def box_term(b: BandBox) -> str:
    return f"⟨{interval(b[0])}, {interval(b[1])}⟩"


def literal(world: str, letter: str, positive: bool) -> str:
    predicate = f"option {world} .{letter.lower()}"
    return predicate if positive else f"¬ ({predicate})"


def world_proofs(geometry: Record, answers: dict[str, str], _seen: Record) -> list[str]:
    out = ["open Hoist", "#print axioms Hoist.optionFromCone"]
    states = geometry["states"]
    for variant, state in states.items():
        prefix = f"hoist_{variant}"
        w = f"{prefix}_world"
        features = f"{prefix}_points"
        out.extend(
            [
                make_point_map(
                    features, "Vec", {key: point(state[key]) for key in FEATURES}
                ),
                f"def {w} : World := ⟨{point(state['pivot'])}, {features}⟩",
                theorem(f"{prefix}_survey", f"Survey {w}"),
                theorem(f"{prefix}_arc", f"MinorSweep {w}"),
            ]
        )
        answer = verdict(state)
        if variant in VARIANTS and answer != answers[variant]:
            raise ValueError("A world verdict differs from the archived answer.")
        verdicts = []
        for letter in "ABCD":
            statement = literal(w, letter, letter in answer)
            verdicts.append(statement)
            out.append(theorem(f"{prefix}_world_option_{letter.lower()}", statement))
        name = "_gt" if variant in VARIANTS else "_control"
        term = ", ".join(f"{prefix}_world_option_{letter.lower()}" for letter in "ABCD")
        out.append(theorem(prefix + name, " ∧ ".join(verdicts), "⟨" + term + "⟩"))

    for variant, (omit, _, _, _) in ALTERNATES.items():
        out.append(
            theorem(
                f"hoist_omit{omit}_agreement",
                f"agreesExcept {omit} hoist_base_world hoist_{variant}_world = true",
            )
        )
        letter = sorted(set(verdict(states["base"])) ^ set(verdict(states[variant])))[
            0
        ].lower()
        correct, incorrect = (
            ("base", variant)
            if letter.upper() in verdict(states["base"])
            else (variant, "base")
        )
        out.append(
            theorem(
                f"hoist_omit{omit}_answer_change",
                f"¬ (option hoist_{correct}_world .{letter} ↔ option hoist_{incorrect}_world .{letter})",
                f"fun h => hoist_{incorrect}_world_option_{letter} (h.mp hoist_{correct}_world_option_{letter})",
            )
        )
    return out


def option_contract(
    options: dict[str, str], answers: dict[str, str], seen: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError(
            "The four receiving-pad descriptions differ from the verification contract."
        )
    out = []
    for variant in VARIANTS:
        prefix = f"hoist_{variant}"
        w, bs, cb = (
            f"{prefix}_{suffix}" for suffix in ("world", "bands", "pivot_band")
        )
        bands = {
            name: (tuple(pair[0]), tuple(pair[1]))
            for name, pair in seen["registered_metrology"][variant]["marks"].items()
        }
        out.extend(
            [
                make_point_map(bs, "Box", {p: box_term(bands[p]) for p in FEATURES}),
                f"def {cb} : Box := {box_term(center_bound(bands))}",
                theorem(f"{prefix}_pivot_check", f"centerFits {bs} {cb}"),
                theorem(
                    f"{prefix}_world_conforms",
                    f"Admissible {bs} {w}",
                    f"⟨{prefix}_survey, by intro m; cases m <;> decide⟩",
                ),
                theorem(
                    f"{prefix}_source_has_witness",
                    f"∃ w : World, Admissible {bs} w",
                    f"⟨{w}, {prefix}_world_conforms⟩",
                ),
                theorem(
                    f"{prefix}_source_arc",
                    f"∀ w : World, Admissible {bs} w → MinorSweep w",
                    f"fun _ h => soundSweep h {prefix}_pivot_check (by decide)",
                ),
            ]
        )
        statements, proved = [], []
        for pad in "ABCD":
            name = option_name(prefix, pad)
            success = pad in answers[variant]
            statement = literal("w", pad, success)
            statements.append(statement)
            proved.append(f"{name} w h")
            lemma = "soundTrue" if success else "soundFalse"
            out.append(
                f"theorem {name} (w : World) (h : Admissible {bs} w) : {statement} :=\n"
                f"  {lemma} h {prefix}_pivot_check (by decide)\n#print axioms {name}"
            )
        out.append(
            theorem(
                f"{prefix}_source",
                f"∀ w : World, Admissible {bs} w → " + " ∧ ".join(statements),
                "fun w h => ⟨" + ", ".join(proved) + "⟩",
            )
        )
    return out


def labels(world: Record) -> dict[str, str]:
    return {variant: world["answers"][variant] for variant in VARIANTS}


RECIPE = Recipe(
    CASE.query,
    "hoist",
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=option_contract,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
