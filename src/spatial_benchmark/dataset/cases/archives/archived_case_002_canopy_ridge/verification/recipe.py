"""Bind observed RGB slope and pad intervals and emit four checked verdicts per scene state."""

from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_002_canopy_ridge.case import (
    CASE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_002_canopy_ridge.layout import (
    CONTROL_VIEWS,
    STATES,
    answer,
    intersection,
)
from spatial_benchmark.dataset.cases.archives.archived_case_002_canopy_ridge.verification.evidence import (
    PAD_ALLOWANCE,
    Profile,
    fit_profile,
    floor_chart,
    floor_edge,
    intersection as meet,
    outward,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, millimetres, theorem
from spatial_benchmark.verification.recipe import Recipe

LETTERS = "ABCD"
Y_WITNESS = 1400


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or world["authored_layout"] != geometry:
        raise ValueError("The photographed geometry differs from the case layout.")
    if world["answers"] != {key: answer(state) for key, state in STATES.items()}:
        raise ValueError(
            "Archived canopy pad answers disagree with the roof intersections."
        )
    records = {
        (row["variant"], row["view"]): row for row in world["captures_inspected"]
    }
    if len(records) != len(world["captures_inspected"]) or set(records) != {
        (variant, index) for variant in VARIANTS for index in range(1, 6)
    }:
        raise ValueError("Missing or repeated camera inspection.")
    for (variant, view), row in records.items():
        f = row["findings"]
        state, side = CONTROL_VIEWS.get(view, (variant, view))
        if (
            f["state"] != state
            or f["camera_side"] != side
            or f["ridge_xz_m"] != [str(v) for v in intersection(STATES[state])]
        ):
            raise ValueError("The camera does not attest the claimed roof geometry.")
        if (
            set(f["silhouette_margin_px"]) != {"ridge", "opposite_roof"}
            or min(f["silhouette_margin_px"].values()) <= 12
        ):
            raise ValueError("A source exposes the crest or the opposite face.")
        gaps = f["build_clearance_m"]
        if (
            gaps["header_y"] <= 0.25
            or gaps["skin_to_rail_z"] <= 0.05
            or abs(gaps["rake_to_rail_z"]) > 0.0001
        ):
            raise ValueError(
                "The marque or its seating geometry interferes with the roof."
            )
    if any(
        not p.startswith(("Optional unopened soil bag", "Optional low courier crate"))
        for p in world["background_props"]
    ):
        raise ValueError("Unknown optional clutter in the canopy world.")
    return [
        "continuous crest and opposite-face occlusion by the evaluated marquee",
        "parallel roof eaves and nonpenetrating rake seats",
        "independent optional clutter inventory",
        "exact rational world and counterfactual ridges",
    ]


def bracket_profiles(left: Profile, right: Profile) -> Record:
    """Bound the roof intersection independently of the location of any pad."""
    # Keep at least 5 mm of vertical separation before accepting a bracket.
    # The search is just a proposal mechanism. Lean checks the final endpoints.
    probes: dict[int, tuple[list[int], list[int]]] = {}

    def heights(x: int) -> tuple[list[int], list[int]]:
        if x not in probes:
            probes[x] = (outward(left.at(x / 1000)), outward(right.at(x / 1000)))
        return probes[x]

    def below_at(x: int, west: bool) -> bool:
        left_z, right_z = heights(x)
        return left_z[1] + 5 <= right_z[0] if west else right_z[1] + 5 <= left_z[0]

    limits = []
    for west in (True, False):
        lo, hi = -4000, 4000
        if not below_at(lo if west else hi, west):
            raise ValueError("The roof profiles lack a bounded intersection.")
        while hi - lo > 5:
            middle = (lo + hi) // 2
            keep = below_at(middle, west)
            if keep == west:
                lo = middle
            else:
                hi = middle
        limits.append(lo if west else hi)
    lo, hi = limits
    if lo >= hi:
        raise ValueError("The source intervals are inconsistent.")
    l0, r0 = heights(lo)
    l1, r1 = heights(hi)
    return {
        "x_mm": limits,
        "left_lo": l0,
        "right_lo": r0,
        "left_hi": l1,
        "right_hi": r1,
    }


def source(root: Path, geometry: Record, world: Record) -> Record:
    obs = read_json(root / "observations.json")
    if not obs["image_axes"].strip() or not obs["image_model"].strip():
        raise ValueError(
            "The source fit requires a reviewed frame alignment and pinhole model."
        )
    inspected = {
        (row["variant"], row["view"]): row for row in world["captures_inspected"]
    }
    result = {}
    for variant, images in original_images(root).items():
        if [frame["view"] for frame in images] != [1, 2]:
            raise ValueError("Read the two rake photos in west-to-east order.")
        profiles, frames, joined, annotations = [], [], [], []
        for item, row in zip(images, obs["frames"][variant], strict=True):
            camera = item["view"]
            receipt = inspected[(variant, camera)]
            if (
                row["sha256"] != item["sha256"]
                or row["view"] != camera
                or item["sha256"] != receipt["sha256"]
            ):
                raise ValueError(
                    "Pixel marks and camera inspections must bind to the exact selected original."
                )
            with Image.open(root / item["path"]) as rgb:
                size = rgb.size
            if list(size) != receipt["findings"]["image_size"] or set(
                row["pads"]
            ) != set(LETTERS):
                raise ValueError(
                    "The native raster or observed pad inventory differs from the reviewed views."
                )
            chart = floor_chart(row, size)
            profiles.append(fit_profile(chart, row, size))
            edges = {}
            for letter, marks in row["pads"].items():
                if set(marks) != {"left", "right", "front", "back"}:
                    raise ValueError(
                        "Each labeled pad requires four observed insert edges."
                    )
                edges[letter] = {
                    name: floor_edge(chart, size, m, int(name in {"front", "back"}))
                    for name, m in marks.items()
                }
            frames.append(edges)
            joined.append({tuple(mark["joint_index"]) for mark in row["paving"]})
            annotations.append(
                {
                    "view": camera,
                    "paving_joints": len(row["paving"]),
                    "fit_residual_m": chart.calibration_residual,
                }
            )
        if len(joined[0] & joined[1]) < 12:
            raise ValueError(
                "The cameras have too few common marked paving intersections."
            )
        pads: dict[str, Record] = {}
        for letter in LETTERS:
            edges = pads.setdefault(letter, {})
            for edge in ("left", "right", "front", "back"):
                band = meet(frames[0][letter][edge], frames[1][letter][edge])
                # The contrasting insert lies just inside the dark physical border.
                band = (
                    (band[0] - PAD_ALLOWANCE, band[1])
                    if edge in {"left", "front"}
                    else (band[0], band[1] + PAD_ALLOWANCE)
                )
                edges[edge] = outward(band)
        bound = bracket_profiles(*profiles)
        lo, hi = bound["x_mm"]
        scored_pads = {}
        for letter, contour in pads.items():
            clearance = min(lo - contour["left"][1], contour["right"][0] - hi)
            if clearance > 0 and contour["front"][1] < Y_WITNESS < contour["back"][0]:
                scored_pads[letter] = clearance
        if len(scored_pads) != 1:
            raise ValueError(
                f"The RGB intervals do not settle one pad in {variant}: {bound}"
            )
        ((chosen, margin),) = scored_pads.items()
        scale_slope = geometry["slope_scale"]
        left, right = (outward(p.slopes, units=scale_slope) for p in profiles)
        result[variant] = bound | {
            "answer": chosen,
            "pad_clearance_mm": margin,
            "paving_frames": annotations,
            "common_joints": len(joined[0] & joined[1]),
            "pads_mm": pads,
            "left_rise": left,
            "right_rise": [-right[1], -right[0]],
            "longitudinal_witness_y_mm": Y_WITNESS,
        }
    return obs | {
        "profile_metrology": result,
        "units": "millimetres and rise/run scaled by 693000",
    }


def mapping(name: str, term_type: str, by_pad: dict[str, str]) -> str:
    return f"def {name} : Pad → {term_type}\n" + "\n".join(
        f"  | .{letter.lower()} => {by_pad[letter]}" for letter in LETTERS
    )


def proposition(world: str, letter: str, positive: bool) -> str:
    claim = f"option {world} .{letter.lower()}"
    return claim if positive else f"¬ ({claim})"


def world_proofs(geom: Record, answers: dict[str, str], seen: Record) -> list[str]:
    pads = {}
    back, front = map(millimetres, reversed(geom["pad_length_limits_m"]))
    half = millimetres(geom["pad_half_width_m"])
    for name, value in geom["pad_centers_m"].items():
        x = millimetres(value)
        pads[name] = f"⟨{x - half}, {x + half}, {front}, {back}⟩"
    out = [
        "open Canopy",
        mapping("canopy_pads", "Footprint", pads),
        "#print axioms Canopy.location",
    ]
    for name, slopes in geom["slopes"].items():
        left, right = slopes
        x, _ = intersection((left, right))
        offset = geom["slope_scale"] * millimetres(geom["eave_height_m"])
        ridge = int(x * 1000)
        prefix = f"canopy_{name}"
        world = f"{prefix}_world"
        answer_for = answer((left, right))
        if name in VARIANTS and answers[name] != answer_for:
            raise ValueError(f"Archived {name} answer is inconsistent.")
        out.extend(
            [
                f"def {world} : World := ⟨{offset + left * 6000}, {offset + right * 6000}, {left}, {right}, {ridge}, 0, 7000, canopy_pads⟩",
                theorem(f"{prefix}_ridge", f"Ridge {world}"),
            ]
        )
        claims, terms = [], []
        for letter in LETTERS:
            statement = proposition(world, letter, letter == answer_for)
            term = f"{prefix}_world_option_{letter.lower()}"
            out.append(theorem(term, statement))
            claims.append(statement)
            terms.append(term)
        out.append(
            theorem(
                f"{prefix}_gt" if name in VARIANTS else f"{prefix}_control",
                " ∧ ".join(claims),
                f"⟨{', '.join(terms)}⟩",
            )
        )
    for control, retained in (
        ("twin", "left"),
        ("omit_left", "right"),
        ("right_shallow", "left"),
        ("right_steep", "left"),
    ):
        a, b = "canopy_base_world", f"canopy_{control}_world"
        relation = f"{a}.{retained}Rise = {b}.{retained}Rise ∧ {a}.{retained}AtZero = {b}.{retained}AtZero"
        out.append(theorem(f"canopy_{control}_retained_profile", relation))
    return out


def option_proofs(
    options: dict[str, str], answers: dict[str, str], seen: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError("The four options differ from the four checked lettered pads.")
    out = []
    for name in VARIANTS:
        item = seen["profile_metrology"][name]
        chosen = item["answer"]
        if chosen != answers[name]:
            raise ValueError("The RGB measurement and exact world disagree.")
        prefix = f"canopy_{name}"
        evidence = f"{prefix}_evidence"
        pads = {
            letter: "⟨"
            + ", ".join(
                interval(edges[side]) for side in ("left", "right", "front", "back")
            )
            + "⟩"
            for letter, edges in item["pads_mm"].items()
        }
        slopes_and_heights = ", ".join(
            interval(item[key])
            for key in (
                "left_rise",
                "right_rise",
                "left_lo",
                "right_lo",
                "left_hi",
                "right_hi",
            )
        )
        lo, hi = item["x_mm"]
        out.extend(
            [
                mapping(f"{prefix}_bounds", "FootprintBounds", pads),
                f"def {evidence} : Evidence := ⟨{lo}, {hi}, {slopes_and_heights}, {prefix}_bounds⟩",
                theorem(f"{prefix}_brackets", f"Brackets {evidence}"),
                theorem(
                    f"{prefix}_world_conforms",
                    f"Admissible {evidence} {prefix}_world",
                    "by\n  refine ⟨by decide, by unfold Interval.Contains; decide, by unfold Interval.Contains; decide, by decide, by decide, by decide, by decide, by decide, ?_⟩\n  intro p\n  cases p <;> decide",
                ),
                theorem(
                    f"{prefix}_source_has_witness",
                    f"∃ w : World, Admissible {evidence} w",
                    f"⟨{prefix}_world, {prefix}_world_conforms⟩",
                ),
            ]
        )
        claims, proved = [], []
        for letter in LETTERS:
            term = option_name(prefix, letter)
            statement = proposition("w", letter, letter == chosen)
            lemma = (
                "soundTrue"
                if letter == chosen
                else "soundWest"
                if letter < chosen
                else "soundEast"
            )
            out.append(
                f"theorem {term} (w : World) (h : Admissible {evidence} w) : {statement} :=\n  {lemma} h {prefix}_brackets (by decide)\n#print axioms {term}"
            )
            claims.append(statement)
            proved.append(f"{term} w h")
        out.append(
            theorem(
                f"{prefix}_source",
                f"∀ w : World, Admissible {evidence} w → " + " ∧ ".join(claims),
                "fun w h => ⟨" + ", ".join(proved) + "⟩",
            )
        )
    return out


def labels(world: Record) -> dict[str, str]:
    return {key: world["answers"][key] for key in VARIANTS}


RECIPE = Recipe(
    CASE.query,
    "canopy",
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
