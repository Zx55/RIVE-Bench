"""Bind image marks to the cord displacement and four keeper verdicts."""

from itertools import product
from math import ceil, floor
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_025_counterweighted_screen.case import CASE
from spatial_benchmark.dataset.cases.case_025_counterweighted_screen.layout import (
    CONTROLS,
    LAYOUT,
    LETTERS,
    ORACLE,
    SOURCES,
    State,
    capture_id,
    keepers,
    verdict,
    verified_state,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

Band = list[int]
Point = tuple[float, float]
MARK_ERROR = 3
ROUTE_UPPER = ("upper_span", "upper_tangent")
ROUTE_RETURN = ("return_span", "return_tangent", "clamp_entry")
ROUTE_BEND = tuple(f"bend_{index}" for index in range(5))


def check_route(entry: Record, state: State) -> None:
    hits = entry["route_ray_hits"]
    expected = {
        **dict.fromkeys(ROUTE_UPPER, "Working upper cord span"),
        "corner_axle": "Fixed pulley axle",
        "clamp": "Clamp load-side bolt",
    }
    if state.runs == 2:
        expected.update(
            {
                **dict.fromkeys(ROUTE_RETURN, "Working lower return span"),
                **dict.fromkeys(ROUTE_BEND, "Slide cord turn"),
                "sheave_axle": "Moving sheave axle",
            }
        )
    else:
        expected["slide_terminal"] = "Slide cord terminal"
        if any(
            hits[key] in {"Working lower return span", "Slide cord turn"}
            for key in (*ROUTE_RETURN, *ROUTE_BEND)
        ):
            raise ValueError("The one-run control shows a false return path.")
    if entry["rail_pixel"] <= entry["image_size"][1] or any(
        hits[key] != obj for key, obj in expected.items()
    ):
        raise ValueError(f"The service photo lacks registered route evidence: {hits}.")


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or world["authored_layout"] != geometry:
        raise ValueError("The world receipt and counterweighted fixture layout differ.")
    if not world["direct_geometry_without_secondary_rays"]:
        raise ValueError(
            "The render must isolate the moving mechanism from secondary rays."
        )
    if world["answers"] != {
        variant: {
            str(index): verdict(variant, verified_state(index))
            for index in (0, *SOURCES)
        }
        for variant in VARIANTS
    }:
        raise ValueError(
            "The archived answer differs from the authored fixture dimensions."
        )
    rows = {
        (r["variant"], r["view"]): r["findings"] for r in world["captures_inspected"]
    }
    if len(rows) != len(world["captures_inspected"]) or set(rows) != set(
        product(VARIANTS, (*SOURCES, *CONTROLS, ORACLE))
    ):
        raise ValueError("The camera and matched omission receipts are incomplete.")
    for (variant, view), entry in rows.items():
        control, original = capture_id(view)
        state = verified_state(control)
        if (entry["control"], entry["original_view"]) != (control, original):
            raise ValueError("An evaluated capture uses the wrong state or camera.")
        if original == 1:
            check_route(entry, state)
        if original in (2, 5) and (
            entry["cord_margin_px"] <= 36
            or entry["pin_hit"] != "Indexing pin handle cap"
        ):
            raise ValueError(
                "The travel photo leaks the cord or obscures the steel pin."
            )
        if original == 3 and (
            entry["bank_margin_px"] <= 50
            or entry["plate_hits"] != ["Sliding counterweight plate"] * 2
        ):
            raise ValueError("The low cage photo obscures the plate or leaks the bank.")
        if original in (4, ORACLE):
            hits = [
                letter
                for letter, hit in entry["keeper_center_hits"].items()
                if "plate" in hit.lower()
            ]
            if hits != ([verdict(variant, state)] if original == ORACLE else []):
                raise ValueError(
                    "The evaluated keeper rays disagree with the plate state."
                )
        if original == 4 and entry["plate_margin_px"] <= 16:
            raise ValueError(
                "The starting plate leaks directly into the keeper photograph."
            )
    return [
        "service photo ray hits identify both tangents, the complete moving bend and the fixed return",
        "rail photos isolate the steel pin and exclude the cord plus return path",
        "lower cage rays see both prior plate edges without exposing the bank",
        "first-stop keeper rays are clear and final private keeper rays hit the predicted plate",
        "all five measured omission alternatives change the geometric options",
    ]


def marked(row: Record, size: tuple[int, int], projected: Record) -> dict[str, Point]:
    if not row["support"].strip():
        raise ValueError("Every original needs visible support for its proposed marks.")
    values = {}
    for key, pair in row["marks"].items():
        if len(pair) != 2 or not all(
            1 < coordinate < extent - 1
            for coordinate, extent in zip(pair, size, strict=True)
        ):
            raise ValueError(f"Original mark is outside the image: {key}, {pair}.")
        if key not in projected or any(
            abs(observed - evaluated) > 5
            for observed, evaluated in zip(pair, projected[key], strict=True)
        ):
            raise ValueError(
                f"Original mark disagrees with the evaluated visible feature: {key}, {pair}."
            )
        values[key] = tuple(pair)
    return values


def band(
    distance_px: float,
    span_px: float,
    pitches: int,
    *,
    projection_pad: int = 0,
    distance_error: int = 2 * MARK_ERROR,
) -> Band:
    scale_error = 2 * MARK_ERROR
    if span_px < 70 * pitches:
        raise ValueError("The two frame reference marks are too close.")
    samples = [
        100 * pitches * (distance_px + measurement) / (span_px + scale)
        for measurement, scale in product(
            (-distance_error, distance_error), (-scale_error, scale_error)
        )
    ]
    return [floor(min(samples)) - projection_pad, ceil(max(samples)) + projection_pad]


def stop_index(points: dict[str, Point]) -> int:
    spacing = points["1200"][0] - points["500"][0]
    pin_offset = points["pin"][0] - points["500"][0]
    low, high = band(pin_offset, spacing, 7, projection_pad=8)
    index = round((low + high) / 200)
    if not 100 * index - 48 < low <= high < 100 * index + 48:
        raise ValueError(
            "The steel indexing pin can be assigned to multiple rail holes."
        )
    return index


def cage_bands(prior: dict[str, Point], bank: dict[str, Point]) -> Record:
    p_x, p_z = prior["datum"]
    k_x, k_z = bank["datum"]
    plate_pitch_ref = prior["datum_below"][1] - p_z
    bank_pitch_ref = k_z - bank["datum_1200"][1]
    for prior_shift, bank_shift in zip(
        (p - q for p, q in zip(prior["index_bolt"], prior["datum"], strict=True)),
        (p - q for p, q in zip(bank["index_bolt"], bank["datum"], strict=True)),
        strict=True,
    ):
        if (
            abs(
                500 * prior_shift / plate_pitch_ref - 1000 * bank_shift / bank_pitch_ref
            )
            > 10
        ):
            raise ValueError(
                "The orange bracket and shared vertical datum hole do not register."
            )
    heights = {
        letter: band(k_z - bank[letter][1], bank_pitch_ref, 10, projection_pad=2)
        for letter in LETTERS
    }
    centers = {
        letter: band(
            bank[letter][0] - k_x,
            bank_pitch_ref,
            10,
            projection_pad=2,
            distance_error=3,
        )
        for letter in LETTERS
    }
    radius_bands = [
        band(
            (bank[f"{letter}_right"][0] - bank[f"{letter}_left"][0]) / 2,
            bank_pitch_ref,
            10,
            distance_error=MARK_ERROR,
        )
        for letter in LETTERS
    ]
    return {
        "low": band(p_z - prior["plate_low"][1], plate_pitch_ref, 5, projection_pad=5),
        "high": band(
            p_z - prior["plate_high"][1], plate_pitch_ref, 5, projection_pad=5
        ),
        "left": band(
            prior["plate_left"][0] - p_x, plate_pitch_ref, 5, projection_pad=4
        ),
        "right": band(
            prior["plate_right"][0] - p_x, plate_pitch_ref, 5, projection_pad=4
        ),
        "lug": band(
            prior["lug_left"][0] - p_x,
            plate_pitch_ref,
            5,
            projection_pad=2,
            distance_error=3,
        ),
        "radius": [min(r[0] for r in radius_bands), max(r[1] for r in radius_bands)],
        "x": centers,
        "z": heights,
    }


def source_verdict(bands: Record, letter: str) -> tuple[bool, bool, bool]:
    keeper_lo, keeper_hi = bands["z"][letter]
    x_lo, x_hi = bands["x"][letter]
    r = bands["radius"][1]
    rise_lo, rise_hi = (2 * value for value in bands["travel"])
    low_lo, low_hi = bands["low"]
    high_lo, high_hi = bands["high"]
    lateral = bands["left"][1] <= x_lo - r and x_hi + r <= bands["right"][0]
    blocked = (
        lateral
        and low_hi + rise_hi <= keeper_lo - r
        and keeper_hi + r <= high_lo + rise_lo
    )
    clear = high_hi + rise_hi < keeper_lo - r or keeper_hi + r < low_lo + rise_lo
    lug_clear = x_hi + r < bands["lug"][0]
    return blocked, clear, lug_clear


def source(root: Path, geometry: Record, world: Record) -> Record:
    observations = read_json(root / "observations.json")
    if (
        not observations["frame_relation"].strip()
        or not observations["public_premises"].strip()
    ):
        raise ValueError("Missing source registration and public geometric premises.")
    by_view = {(r["variant"], r["view"]): r for r in world["captures_inspected"]}
    results = {}
    for variant, images in original_images(root).items():
        if tuple(r["view"] for r in images) != SOURCES:
            raise ValueError(
                "The original packet requires the five views in source order."
            )
        marks = {}
        for frame, row in zip(images, observations["frames"][variant], strict=True):
            view = frame["view"]
            receipt = by_view[variant, view]
            if (row["view"], row["sha256"]) != (view, frame["sha256"]) or receipt[
                "sha256"
            ] != frame["sha256"]:
                raise ValueError(
                    "An original source mark or receipt addresses a different PNG."
                )
            with Image.open(root / frame["path"]) as image:
                if list(image.size) != receipt["findings"]["image_size"]:
                    raise ValueError(
                        "An annotated original differs from its native image size."
                    )
                marks[view] = marked(row, image.size, receipt["findings"]["pixels"])
                if view == 1:
                    if row["return_to_fixed_clamp"] is not True:
                        raise ValueError(
                            "The underdetermined routing cannot yield the two-run rule."
                        )
                    for key in (*ROUTE_UPPER, *ROUTE_RETURN, *ROUTE_BEND):
                        red, _, blue = image.getpixel(
                            tuple(map(round, marks[view][key]))
                        )[:3]
                        if red - blue < 18:
                            raise ValueError(
                                "A route mark does not sample the visible golden cord."
                            )
        if marks[1]["return_span"][1] - marks[1]["upper_span"][1] < 80:
            raise ValueError("The two marked longitudinal runs are not separated.")
        if any(
            abs(a - b) > 2 * MARK_ERROR
            for a, b in zip(marks[2]["index_bolt"], marks[5]["index_bolt"], strict=True)
        ):
            raise ValueError(
                "The rail shots do not share the same orange bracket datum."
            )
        first_idx, second_idx = stop_index(marks[2]), stop_index(marks[5])
        travel = 100 * (second_idx - first_idx)
        if travel <= 0:
            raise ValueError("The source does not establish rightward slide travel.")
        b = cage_bands(marks[3], marks[4]) | {
            "travel": [travel - 8, travel + 8],
            "rail_stop_indices": [first_idx, second_idx],
        }
        checks = {letter: source_verdict(b, letter) for letter in LETTERS}
        winners = [letter for letter, (blocked, _, _) in checks.items() if blocked]
        if len(winners) != 1 or any(
            blocked == clear or not lug_clear
            for blocked, clear, lug_clear in checks.values()
        ):
            raise ValueError(
                f"The marked RGB bounds do not settle the keeper apertures: {b} {checks}"
            )
        results[variant] = b | {"answer": winners[0]}
    return observations | {"measurement_bands": results}


def mapping(name: str, lean_type: str, terms: dict[str, str]) -> str:
    return f"def {name} : Mark → {lean_type}\n" + "\n".join(
        f"  | .{letter.lower()} => {term}" for letter, term in terms.items()
    )


def as_fields(state: State) -> list[int]:
    datum = 200
    plate = LAYOUT["plate"]
    x_origin = LAYOUT["cage_datum"]["x"]
    return [
        state.slide_start,
        state.slide_stop,
        state.plate_start - datum,
        state.plate_stop - datum,
        state.plate_start - plate["half_height"] - datum,
        state.plate_start + plate["half_height"] - datum,
        plate["x"] - plate["half_width"] - x_origin,
        plate["x"] + plate["half_width"] - x_origin,
        plate["eye_x"] - plate["lug_half_width"] - x_origin,
        LAYOUT["bank"]["hole_radius"],
    ]


def mark_term(pick: str) -> str:
    return f".{pick.lower()}"


def exact_proofs(geometry: Record, answers: dict[str, str], seen: Record) -> list[str]:
    output = ["open Workshop"]
    for variant in VARIANTS:
        for control in (0, *SOURCES):
            state = verified_state(control)
            prefix = f"screen_{variant}" + (f"_omit_{control}" if control else "")
            case = f"{prefix}_world"
            winner = verdict(variant, state)
            if not control and winner != answers[variant]:
                raise ValueError("The exact and archived keeper labels differ.")
            output.append(
                mapping(
                    f"{prefix}_heights",
                    "Int",
                    {
                        letter: str(z - 200)
                        for letter, z in keepers(variant, state).items()
                    },
                )
            )
            x = LAYOUT["plate"]["x"] - LAYOUT["cage_datum"]["x"]
            fields = [
                str(state.runs == 2).lower(),
                *map(str, as_fields(state)),
                f"(fun _ => {x})",
                f"{prefix}_heights",
            ]
            output.append(f"def {case} : World := ⟨{', '.join(fields)}⟩")
            claims = [f"ExactValid {case}"]
            for letter in LETTERS:
                t = mark_term(letter)
                claims.append(f"LugClear {case} {t}")
                statement = (
                    f"Obstructed {case} {t}"
                    if letter == winner
                    else f"Clear {case} {t}"
                )
                output.append(
                    theorem(f"{prefix}_world_option_{letter.lower()}", statement)
                )
                claims.append(statement)
            output.append(
                theorem(
                    f"{prefix}_{'control' if control else 'gt'}", " ∧ ".join(claims)
                )
            )
    return output


def interval_term(pair: Band) -> str:
    return f"⟨{pair[0]}, {pair[1]}⟩"


def source_proofs(
    options: dict[str, str], answers: dict[str, str], seen: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError(
            "The four source predicates must match the colored keeper options."
        )
    output = []
    for variant, winner in answers.items():
        prefix = f"screen_{variant}"
        names = seen["measurement_bands"][variant]
        if winner != names["answer"]:
            raise ValueError("The exact and source aperture labels differ.")
        x_map, z_map, evidence = (
            f"{prefix}_x_bands",
            f"{prefix}_z_bands",
            f"{prefix}_seen",
        )
        output += [
            mapping(
                x_map, "Interval", {k: interval_term(v) for k, v in names["x"].items()}
            ),
            mapping(
                z_map, "Interval", {k: interval_term(v) for k, v in names["z"].items()}
            ),
        ]
        scalar = [
            interval_term(names[key])
            for key in ("travel", "low", "high", "left", "right", "lug", "radius")
        ]
        output.append(
            f"def {evidence} : Evidence := ⟨{', '.join((*scalar, x_map, z_map))}⟩"
        )
        model = f"{prefix}_world"
        proof = (
            "by\n  refine ⟨by decide, by decide, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩\n"
            "  all_goals first\n"
            "    | unfold Interval.Contains; decide\n"
            "    | intro p; cases p <;> unfold Interval.Contains <;> decide"
        )
        output.append(
            theorem(f"{prefix}_matches_source", f"Admissible {evidence} {model}", proof)
        )
        output.append(
            theorem(
                f"{prefix}_source_has_witness",
                f"∃ w, Admissible {evidence} w",
                f"⟨{model}, {prefix}_matches_source⟩",
            )
        )
        claims, terms = [], []
        for letter in LETTERS:
            t = mark_term(letter)
            name = option_name(prefix, letter)
            cover = f"Obstructed w {t}"
            if letter == winner:
                claim = cover
                body = f"coveredInEveryCompletion h {t} (by decide)"
            else:
                claim = f"¬ ({cover})"
                body = f"clearExcludesObstruction (clearInEveryCompletion h {t} (by decide))"
            output.append(
                f"theorem {name} (w : World) (h : Admissible {evidence} w) : {claim} :=\n"
                f"  {body}\n#print axioms {name}"
            )
            lug = f"{prefix}_lug_{letter.lower()}"
            lug_claim = f"LugClear w {t}"
            output.append(
                f"theorem {lug} (w : World) (h : Admissible {evidence} w) : {lug_claim} :=\n"
                f"  lugOutsideEveryCompletion h {t} (by decide)\n#print axioms {lug}"
            )
            claims.extend((claim, lug_claim))
            terms.extend((f"{name} w h", f"{lug} w h"))
        output.append(
            theorem(
                f"{prefix}_source",
                f"∀ w : World, Admissible {evidence} w → " + " ∧ ".join(claims),
                "fun w h => ⟨" + ", ".join(terms) + "⟩",
            )
        )
    return output


def labels(world: Record) -> dict[str, str]:
    return {variant: world["answers"][variant]["0"] for variant in VARIANTS}


RECIPE = Recipe(
    CASE.query,
    "screen",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
