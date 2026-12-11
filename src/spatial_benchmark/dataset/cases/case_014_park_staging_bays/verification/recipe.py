"""Check park camera contracts and emit complete world and source certificates."""

from math import hypot
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_014_park_staging_bays.case import CASE
from spatial_benchmark.dataset.cases.case_014_park_staging_bays.layout import (
    BANK_ROUTE,
    BASE,
    BAYS,
    CONTROLS,
    CONTROL_IDS,
    DIMENSIONS,
    FRAME_HEIGHT,
    JOINS,
    LETTERS,
    ORIGINALS,
    ROUTE,
    TWIN,
    TRAVERSAL_ORDER,
    World,
    samples,
    shot,
    source_for_view,
    state_for_view,
    world_record,
)
from spatial_benchmark.dataset.cases.case_014_park_staging_bays.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "park_staging"
Frames = dict[tuple[str, int], Record]


def in_crop(mark: list[float], view: int, margin: float = 0) -> bool:
    return all(
        margin < angle < size - margin
        for angle, size in zip(mark, DIMENSIONS[view], strict=True)
    )


def clips_crop(line: list[list[float]], size: tuple[int, int]) -> bool:
    lo, hi = 0.0, 1.0
    for a, b, span in zip(*line, size, strict=True):
        if a == b:
            if not 0 <= a <= span:
                return False
            continue
        ends = sorted((-a / (b - a), (span - a) / (b - a)))
        lo, hi = max(lo, ends[0]), min(hi, ends[1])
    return lo <= hi


def inspect_beams(frame: Record) -> None:
    back = frame["camera_backward"]
    if (
        abs(back[2]) > 1e-5
        or abs(back[0]) > 1e-5
        or frame["ground_row"] < DIMENSIONS[7][1] + 50
    ):
        raise ValueError(
            "The height camera no longer has a horizontal ground-free chart."
        )
    for bay, cues in frame["beams"].items():
        if (
            len(cues["beam_face_hits"]) != 5
            or len(cues["tab_hits"]) != 2
            or any(
                not hit.startswith(f"Clearance beam {bay}")
                for hit in cues["beam_face_hits"]
            )
            or any(
                not hit.startswith(f"Locating yellow tab {bay}")
                for hit in cues["tab_hits"]
            )
        ):
            raise ValueError(
                f"A measured edge or clearance tab is occluded for bay {bay}."
            )
        if not all(
            in_crop(mark, 7, 12)
            for mark in (*cues["underside"], *cues["tabs"], cues["sign"])
        ):
            raise ValueError(f"A necessary bay header needs more framing: {bay}.")


def check_crossings(frame: Record) -> None:
    for landmark, row in frame["crossings"].items():
        rays = row["ray_hits"]
        if "slotted steel trench" not in rays["crossing"] or any(
            "bronze inlay" not in rays[key] for key in ("before", "after")
        ):
            raise ValueError(
                f"A grade crossing or its aligned stripe is hidden at {landmark}."
            )
        if not all(
            in_crop(point, frame["original"], 26) for point in row["marks"].values()
        ):
            raise ValueError(
                f"A proper crossing lies against a crop edge at {landmark}."
            )


def support_path(frames: list[Record], path: tuple[tuple[int, int], ...]) -> None:
    coverage = {index for frame in frames for index, _, _, _, _ in frame["coverage"]}
    featured = {
        index
        for frame in frames
        for index, _, _, label, _ in frame["coverage"]
        if label
    }
    path_points = samples(path)
    if coverage != set(range(len(path_points))) or any(
        path_points[index] not in path for index in coverage - featured
    ):
        raise ValueError(
            "Some continuous inlay interval is outside the unoccluded camera union."
        )


def check_returns(frame: Record, camera: Record) -> None:
    original = frame["original"]
    bounds = frame["unphotographed_returns"]
    if any(
        clips_crop(bounds[key], DIMENSIONS[original])
        for key in ("north_edge_pixels", "south_edge_pixels")
    ):
        raise ValueError(
            "A branch return becomes directly visible across the path view."
        )
    width = DIMENSIONS[original][0]
    shift = 5350 * width / frame["width_mm"] * abs(camera["matrix_world"][1][0])
    u = bounds["balancing_center_pixel"][0]
    if not (u + shift < -20 or u - shift > width + 20):
        raise ValueError("The unphotographed connector has entered an original.")
    depth_shift = 40 * width / frame["width_mm"] * hypot(*frame["camera_backward"][:2])
    if depth_shift > 1:
        raise ValueError(
            "The grate depth exceeds the admitted stripe projection allowance."
        )


def check_anchor(frame: Record, subject: str, surface: str) -> None:
    row = frame["features"].get(subject)
    if (
        not row
        or surface not in row["hit"]
        or not in_crop(row["mark"], frame["original"], 14)
    ):
        raise ValueError(
            f"The marked physical datum {subject} is missing in the evaluated view."
        )


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or world["authored_layout"] != geometry:
        raise ValueError("The render and proof must use the same garden geometry.")
    if world["stage"] != "dressed" or not world["extra_clutter"]:
        raise ValueError(
            "Review all final dressed originals and the matched control captures."
        )
    entries: Frames = {(row["variant"], row["view"]): row for row in world["frames"]}
    expected = {(variant, view) for variant in VARIANTS for view in ORIGINALS} | {
        ("base", view) for view in CONTROL_IDS
    }
    if set(entries) != expected or len(entries) != len(world["frames"]):
        raise ValueError(
            "A matched case render dropped a required original or control."
        )
    for (variant, view), row in entries.items():
        frame, camera = row["findings"], row["camera"]
        original = source_for_view(view)
        base = entries["base", original]["camera"]
        if (
            frame["camera_type"] != "ORTHO"
            or frame["original"] != original
            or frame["control"] != view // 10
            or frame["size"] != list(DIMENSIONS[original])
            or frame["width_mm"] != round(1000 * shot(original)["width_m"])
            or frame["state"] != state_for_view(variant, view).name
            or camera["matrix_world"] != base["matrix_world"]
            or camera["lens_mm"] != base["lens_mm"]
        ):
            raise ValueError(
                f"The camera or physical state differs in a matched 019 frame: {variant}/{view}."
            )
        if original == 7:
            inspect_beams(frame)
        else:
            check_crossings(frame)
            if view in ORIGINALS:
                check_returns(frame, camera)
    for variant in VARIANTS:
        walked = {view: entries[variant, view]["findings"] for view in TRAVERSAL_ORDER}
        support_path(list(walked.values()), ROUTE)
        bank = entries[variant, 6]["findings"]
        support_path([bank], BANK_ROUTE)
        check_anchor(walked[1], "start_sill", "Striped service sill")
        check_anchor(walked[4], "socket", "survey socket central bore")
        check_anchor(bank, "checker", "Checkered outside sill")
        for bay in LETTERS:
            check_anchor(bank, f"floor:{bay}", f"Floor badge {bay}")
        for interface in JOINS:
            a, b = map(int, interface.split("-"))
            first, second = (walked[view]["joins"][interface] for view in (a, b))
            if not all(
                name.split(".")[0] == other.split(".")[0]
                for name, other in zip(first["hits"], second["hits"], strict=True)
            ):
                raise ValueError("An overlap binds differing physical survey fixtures.")
            for view, join in ((a, first), (b, second)):
                if not all(in_crop(mark, view, 18) for mark in join["marks"]):
                    raise ValueError(
                        "A shared survey register must be exposed by both photographs."
                    )
    return [
        "exact simple closed loop and transverse path intersections in all feasible worlds",
        "same camera matrices, orthographic extents, byte dimensions, and state IDs in all 63 captures",
        "camera union covers both continuous strips, thresholds, socket, four shared joins, and all proper crossings",
        "the north and south returns and balancing segment stay outside all relevant original view footprints",
        "front-facing header contains all measured beams, tabs and letters and excludes the ground",
        "floor-to-grate depth displacement stays below one native image pixel",
    ]


def front_band(values: list[int]) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def branches(values: dict[str, str]) -> str:
    return "\n".join(f"  | .{letter.lower()} => {values[letter]}" for letter in LETTERS)


def lean_list(values: list[object]) -> str:
    return "[" + ", ".join(map(str, values)) + "]"


def state_term(stem: str, world: World) -> str:
    state = world_record(world)
    heights = {
        bay: str(height - FRAME_HEIGHT) for bay, height in world.beam_undersides.items()
    }
    return (
        f"def {stem} : ParkStaging.State where\n"
        f"  walkCrossings := {lean_list(state['walkway_crossings'])}\n"
        f"  bankCrossings := {lean_list(state['bank_crossings'])}\n"
        f"  center\n{branches({bay: str(x) for bay, x in BAYS.items()})}\n"
        f"  beamAboveTab\n{branches(heights)}"
    )


def evidence_term(stem: str, read: Record) -> str:
    lanes = read["bank"]["from_camera_chart_mm"]
    low, high = lanes["drains"]
    clear = {bay: read["vertical_clearance"][bay]["above_tab_mm"] for bay in LETTERS}
    return (
        f"def {stem} : ParkStaging.Evidence where\n"
        f"  registeredCrossings := {lean_list(read['unique_walkway_crossings'])}\n"
        f"  firstCut := {front_band(low)}\n"
        f"  secondCut := {front_band(high)}\n"
        f"  bayCenters\n{branches({bay: front_band(band) for bay, band in lanes['bays'].items()})}\n"
        f"  clearance\n{branches({bay: front_band(band) for bay, band in clear.items()})}"
    )


def option_claim(world: str, bay: str, positive: bool) -> str:
    truth = f"ParkStaging.Qualifies {world} .{bay.lower()}"
    return truth if positive else f"¬ {truth}"


def labels(world: Record) -> dict[str, str]:
    return {
        "base": world["authored_layout"]["base"]["answer"],
        "twin": world["authored_layout"]["twin"]["answer"],
    }


def proofs(geometry: Record, answers: dict[str, str], source: Record) -> list[str]:
    result = ["open ParkStaging", "#print axioms ParkStaging.toggle"]
    models = {
        "base": BASE,
        "twin": TWIN,
        **{f"omit{i}": world for i, world in CONTROLS.items()},
    }
    for label, model in models.items():
        stem = f"{PREFIX}_{label}"
        world_name = f"{stem}_world"
        record = world_record(model)
        answer = record["answer"]
        result.append(state_term(world_name, model))
        result.append(
            theorem(
                f"{stem}_{'gt' if label in VARIANTS else 'counterexample'}",
                f"ParkStaging.selected {world_name} = {lean_list(['.' + letter.lower() for letter in answer])}",
            )
        )
        result.extend(
            theorem(
                f"{stem}_world_option_{bay.lower()}",
                option_claim(world_name, bay, bay in answer),
            )
            for bay in LETTERS
        )
        if label == "omit3":
            crossings = f"{stem}_world_walkway"
            result.append(
                f"def {crossings} : List Int := {lean_list(record['walkway_crossings'])}"
            )
            result.append(
                theorem(
                    f"{stem}_distinct_extra_crossing",
                    f"ParkStaging.odd {crossings} = false",
                )
            )
        if label not in VARIANTS:
            continue
        if answer != answers[label]:
            raise ValueError("A frozen release label differs from its exact geometry.")
        evidence = f"{stem}_evidence"
        reading = source["readings"][label]
        result.append(evidence_term(evidence, reading))
        depictions = [
            lean_list(list(reading["per_photo"][str(view)]["crossings"]))
            for view in TRAVERSAL_ORDER
        ]
        photo_pairs = f"{stem}_photo_crossings"
        result.append(f"def {photo_pairs} : List (List Int) := {lean_list(depictions)}")
        result.append(
            theorem(
                f"{stem}_eight_crossing_depictions", f"{photo_pairs}.flatten.length = 8"
            )
        )
        result.append(
            theorem(
                f"{stem}_physical_repeat_registered",
                f"{photo_pairs}.flatten.eraseDups = {evidence}.registeredCrossings",
            )
        )
        a, b = record["bank_crossings"]
        witness = (
            "by\n  constructor\n  · decide\n"
            f"  · exact ⟨{a}, {b}, by decide⟩\n"
            "  · intro bay\n    cases bay <;> decide\n"
            "  · intro bay\n    cases bay <;> decide"
        )
        result.append(
            theorem(
                f"{stem}_compatible_witness",
                f"ParkStaging.Compatible {evidence} {world_name}",
                witness,
            )
        )
        result.append(
            theorem(
                f"{stem}_odd_registered_crossings",
                f"ParkStaging.odd {evidence}.registeredCrossings = true",
            )
        )
    return result


def option_proofs(
    options: dict[str, str], answers: dict[str, str], source: Record
) -> list[str]:
    if set(options) != set(LETTERS):
        raise ValueError("The staging scene expects four independent choices.")
    result = []
    for variant in VARIANTS:
        prefix = f"{PREFIX}_{variant}"
        seen = f"{prefix}_evidence"
        answer = answers[variant]
        read = source["readings"][variant]
        hypothesis = (
            f"∀ world : ParkStaging.State, ParkStaging.Compatible {seen} world → "
        )
        names = []
        prop = []
        odd = f"{prefix}_odd_registered_crossings"
        for bay in LETTERS:
            label = f".{bay.lower()}"
            claim = option_claim("world", bay, bay in answer)
            height = read["vertical_clearance"][bay]["above_tab_mm"]
            if bay in answer:
                proof = f"ParkStaging.accepts h {odd} (by decide : ParkStaging.InBank {seen} {label}) (by decide)"
            elif height[1] <= 0:
                proof = f"ParkStaging.too_low h (by decide : ({seen}.clearance {label}).hi ≤ 0)"
            else:
                proof = f"ParkStaging.opposite_side h {odd} (by decide : ParkStaging.PastBank {seen} {label})"
            name = option_name(prefix, bay)
            names.append(f"{name} world h")
            prop.append(f"({claim})")
            result.append(
                theorem(name, hypothesis + claim, f"by intro world h; exact {proof}")
            )
        result.append(
            theorem(
                f"{prefix}_source",
                hypothesis + " ∧ ".join(prop),
                f"by intro world h; exact ⟨{', '.join(names)}⟩",
            )
        )
    return result


RECIPE = Recipe(
    CASE.query,
    PREFIX,
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
