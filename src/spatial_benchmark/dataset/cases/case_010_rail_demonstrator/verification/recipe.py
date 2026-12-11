"""Connect indexed rail motion and photographed reach bands to the Lean kernel."""

from itertools import product
from json import dumps, loads
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.layout import (
    ARM_SIZE,
    FILM_SIZE,
    PRIVATE,
    QUERY,
    SOURCE,
    decode,
    geometry as layout,
)
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.motion import (
    CARRIER_RADIUS,
    HOOD,
    PAD_RADIUS,
    WORLDS,
    World,
    verdict,
)
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "indexed_rail"


def opacity_margin(
    camera: Record,
    footprint: tuple[float, float, float, float],
    heights: tuple[float, float],
    plane: float,
    cover: tuple[float, float, float, float],
) -> float:
    # The inverse orthographic rays meet the cover in an affine image of the
    # whole potentially changing prism. Its minimum edge gap is at a corner.
    matrix = camera["matrix_world"]
    dx, dy, dz = (-matrix[i][2] for i in range(3))
    assert dz < 0
    margins = []
    for x, y, z in product(
        (footprint[0], footprint[2]), (footprint[1], footprint[3]), heights
    ):
        alpha = (plane - z) / dz
        u, v = x + alpha * dx, y + alpha * dy
        margins.append(min(u - cover[0], cover[2] - u, v - cover[1], cover[3] - v))
    return min(margins)


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != loads(dumps(layout())) or world["authored_layout"] != geometry:
        raise ValueError("The native motion model differs from the frozen scene.")
    if (
        world["case_id"] != "rail_demonstrator"
        or world["stage"] != "dressed"
        or not world["extra_clutter"]
    ):
        raise ValueError("The motion check requires the dressed original pool.")
    expected = {(variant, view) for variant in VARIANTS for view in SOURCE}
    expected.update(("base", view) for view in PRIVATE)
    rows = {(row["variant"], row["view"]): row for row in world["captures"]}
    if rows.keys() != expected or len(rows) != len(world["captures"]):
        raise ValueError("The matched motion and calibration witnesses are incomplete.")
    guide_gaps, pad_gaps = [], []
    for (variant, view), row in rows.items():
        role, state = decode(view, variant)
        note = row["findings"]
        base_camera = rows["base", role]["camera"]
        if (
            note["role"] != role
            or note["state"] != state
            or note["native_size"] != list(ARM_SIZE if role == 6 else FILM_SIZE)
            or row["camera"]["matrix_world"] != base_camera["matrix_world"]
        ):
            raise ValueError("A private control uses the wrong physical camera.")
        if role in (1, 3, 4, 5):
            guide_gaps.append(
                opacity_margin(
                    row["camera"], (1040, -519, 1980, 519), (1115, 1136), 1389, HOOD
                )
            )
            for x, y in WORLDS[state].pads:
                pupil = (x - PAD_RADIUS, y - PAD_RADIUS, x + PAD_RADIUS, y + PAD_RADIUS)
                pad_gaps.append(
                    opacity_margin(
                        row["camera"],
                        pupil,
                        (801, 824),
                        1110,
                        (-470, -1000, 3550, 1000),
                    )
                )
            if note["hidden_guide_rays"] < 30 or note["hidden_pad_rays"] != 20:
                raise ValueError("Raised hood or cover loses an opacity witness.")
        if role in (2, 7):
            if (
                note["moving_shell_to_hood_walls_lower_mm"] <= 15
                or note["full_arm_sweep_to_supports_lower_mm"] <= 50
                or note["above_shell_mm"] < 110
            ):
                raise ValueError("A whole-path clearance bound failed.")
        if role == 2 and note["open_route_samples"] < 150:
            raise ValueError(
                "The open rail survey fails to witness both physical paths."
            )
    guide_margin, pad_margin = min(guide_gaps), min(pad_gaps)
    if guide_margin <= 10 or pad_margin <= 10:
        raise ValueError(
            "A variable physical part can escape the closed opaque rectangle."
        )
    return [
        "native survey cameras, marker axes, installed topology and camera roles bind to one frozen scene",
        "all chronological photos show both observed carriages and cover the changed guide and receiver geometry",
        "curved return rails and motion envelopes clear the hood; the lower stalk plane intersects the fixed post height",
        f"whole-prism orthographic cover margins: hidden guides {guide_margin:.3f} mm and hidden pads {pad_margin:.3f} mm",
        "the seven interventions bind recaptured changed views to the original retained poses",
    ]


def labels(world: Record) -> dict[str, str]:
    layout_worlds = world["authored_layout"]["motion_and_reach"]["worlds"]
    return {name: layout_worlds[name]["reach"]["answer"] for name in VARIANTS}


def state_term(state: tuple[int, int] | list[int]) -> str:
    return f"pair {state[0]} {state[1]}"


def state_list(states: list[list[int]] | tuple[tuple[int, int], ...]) -> str:
    return "[" + ", ".join(map(state_term, states)) + "]"


def mode(world: World) -> str:
    return "true" if world.connector == "returns" else "false"


def box(value: list[list[int]]) -> str:
    return f"⟨{interval(value[0])}, {interval(value[1])}⟩"


def exact_world(name: str, model: World) -> str:
    arms = "\n".join(
        f"    | .{letter.lower()} => ⟨{x}, {y}⟩"
        for letter, (x, y) in zip("ABCD", model.pads, strict=True)
    )
    return (
        f"def {name} : IndexedRail.World where\n"
        f"  returns := {mode(model)}\n"
        f"  run := {state_list(model.occupancies)}\n"
        f"  endStop := {model.occupancies[-1][0]}\n"
        f"  radius := {model.arm_radius}\n"
        f"  clockwise := {str(model.clockwise).lower()}\n"
        f"  pads := fun\n{arms}"
    )


def route_box(path: list[list[float]]) -> list[list[int]]:
    return [
        [
            floor(min(point[axis] for point in path)) - 1,
            ceil(max(point[axis] for point in path)) + 1,
        ]
        for axis in (0, 1)
    ]


def state_proofs(key: str, world_record: Record) -> list[str]:
    model = WORLDS[key]
    name = f"{PREFIX}_{key.replace('-', '_')}"
    choice_term = (
        "[" + ", ".join(f"Pad.{p.lower()}" for p in verdict(model)["answer"]) + "]"
    )
    emitted = [
        exact_world(f"{name}_world", model),
        theorem(f"{name}_gt", f"choices {name}_world = {choice_term}"),
        theorem(
            f"{name}_legal_pulses",
            f"valid {name}_world.returns {name}_world.run = true",
        ),
        theorem(
            f"{name}_end",
            f"({name}_world.run.getLast?).map Prod.fst = some {name}_world.endStop",
        ),
    ]
    for i, pulse in enumerate(world_record["transition_checks"], 1):
        lbox, rbox = (box(route_box(p)) for p in pulse["paths_mm"])
        p = f"{name}_motion_{i}"
        emitted += [
            f"def {p}_left : IndexedRail.Box := {lbox}",
            f"def {p}_right : IndexedRail.Box := {rbox}",
            theorem(
                f"{p}_disjoint",
                f"∀ a b : IndexedRail.Point, Contains {p}_left a → Contains {p}_right b → square {2 * CARRIER_RADIUS} < d2 a b",
                "by intro a b ha hb; exact shellsSeparate ha hb (by decide)",
            ),
            theorem(
                f"{p}_speed_bound",
                f"({ceil(max(pulse['length_mm']) + 1)} : Int) < 1680",
            ),
        ]
    if key.startswith("omit-"):
        omitted = int(key[-1])
        emitted += [
            theorem(
                f"{name}_retained_roles",
                f"([1, 2, 3, 4, 5, 6, 7].erase {omitted}).all (fun role => "
                f"cameraEvidence {name}_world role == cameraEvidence {PREFIX}_base_world role) = true",
            ),
            theorem(
                f"{name}_changed_answer",
                f"choices {name}_world ≠ choices {PREFIX}_base_world",
            ),
            theorem(
                f"{name}_changed_role",
                f"cameraEvidence {name}_world {omitted} ≠ cameraEvidence {PREFIX}_base_world {omitted}",
            ),
        ]
    return emitted


def proofs(
    geometry: Record, archived: dict[str, str], source_receipt: Record
) -> list[str]:
    result = [
        "open IndexedRail",
        "set_option maxRecDepth 10000",
        "set_option maxHeartbeats 0",
        "#print axioms IndexedRail.distanceIn",
        "#print axioms IndexedRail.certainHit",
        "#print axioms IndexedRail.certainMiss",
        "#print axioms IndexedRail.shellsSeparate",
    ]
    for idx, (x, y) in enumerate(geometry["track_stops_mm"]):
        result.append(
            theorem(
                f"{PREFIX}_stop_{idx}",
                f"(stopPoint {idx}).x = {x} ∧ (stopPoint {idx}).y = {y}",
            )
        )
    for key, record in geometry["motion_and_reach"]["worlds"].items():
        if key in VARIANTS and record["reach"]["answer"] != archived[key]:
            raise ValueError("Archived answer swapped from the authored world.")
        if source_receipt["readings"][key]["answer"] != record["reach"]["answer"]:
            raise ValueError(f"RGB evidence does not recover result for {key}.")
        result.extend(state_proofs(key, record))
    return result


def option_proofs(
    options: dict[str, str], archived: dict[str, str], source_receipt: Record
) -> list[str]:
    if set(options) != set("ABCD"):
        raise ValueError("Exactly four target circles are required.")
    result = []
    for variant in VARIANTS:
        prefix = f"{PREFIX}_{variant}"
        model = WORLDS[variant]
        observed = source_receipt["readings"][variant]
        occupancy = observed["observed_occupancies"]
        initial = state_term(occupancy["1"]["occupancy"])
        later = state_list([occupancy[str(i)]["occupancy"] for i in (3, 4, 5)])
        target = observed["terminal_candidates"][0]
        considered = f"identities {mode(model)} ({initial}) {later}"
        result += [
            f"def {prefix}_center : IndexedRail.Box := {box(observed['target_box_mm'])}",
            f"def {prefix}_radius : IndexedRail.Band := {interval(observed['radius_band_mm'])}",
            theorem(f"{prefix}_unique_stop", f"{considered} = [{target}]"),
            theorem(
                f"{prefix}_center_compatible",
                f"Contains {prefix}_center (stopPoint {prefix}_world.endStop)",
                "by unfold Contains In; decide",
            ),
            theorem(
                f"{prefix}_radius_compatible",
                f"In {prefix}_radius {prefix}_world.radius",
                "by unfold In; decide",
            ),
        ]
        goals, hypotheses, checked_options = [], [], []
        for letter, pad in zip("ABCD", observed["pads_boxes_mm"], strict=True):
            p = letter.lower()
            name = option_name(prefix, letter)
            observed_box = f"{prefix}_pad_{p}"
            sweep = f"sweepClear {prefix}_world Pad.{p} = true"
            proposition = f"d2 center {p} ≤ square reach ∧ {sweep}"
            witness = observed["sweep"]["checks"].get(letter)
            if letter in archived[variant]:
                proof = f"by intro center {p} reach hc hp hr; exact ⟨certainHit hc hp hr (by decide), by decide⟩"
            else:
                proposition = f"¬ ({proposition})"
                if witness is not None:
                    proof = f"by intro center {p} reach hc hp hr h; exact (by decide : ¬ ({sweep})) h.2"
                else:
                    proof = f"by intro center {p} reach hc hp hr h; exact certainMiss hc hp hr (by decide) h.1"
            exact = f"reaches {prefix}_world Pad.{p}"
            if letter not in archived[variant]:
                exact = f"¬ ({exact})"
            if witness is not None:
                margin_key = next(key for key in witness if key.endswith("margin_mm"))
                margin = floor(witness[margin_key] * 1000)
                result.append(
                    theorem(f"{name}_visible_sweep_margin", f"(0 : Int) < {margin}")
                )
            result += [
                theorem(f"{name}_world", exact, "by unfold reaches; decide"),
                f"def {observed_box} : IndexedRail.Box := {box(pad)}",
                theorem(
                    f"{prefix}_world_{p}_compatible",
                    f"Contains {observed_box} ({prefix}_world.pads Pad.{p})",
                    "by unfold Contains In; decide",
                ),
                theorem(
                    name,
                    f"∀ (center {p} : IndexedRail.Point) (reach : Int), Contains {prefix}_center center → "
                    f"Contains {observed_box} {p} → In {prefix}_radius reach → {proposition}",
                    proof,
                ),
            ]
            goals.append(proposition)
            hypotheses.append(f"Contains {observed_box} {p}")
            checked_options.append(f"{name} center {p} reach hc h{p}_pad hr")
        goals_joined = " ∧ ".join([f"stop = {target}", *[f"({g})" for g in goals]])
        result.append(
            theorem(
                f"{prefix}_source",
                f"∀ (stop : Stop) (center a b c d : IndexedRail.Point) (reach : Int), stop ∈ ({considered}) → "
                f"Contains {prefix}_center center → In {prefix}_radius reach → "
                + " → ".join(hypotheses)
                + f" → {goals_joined}",
                "by\n"
                "  intro stop center a b c d reach hstop hc hr ha_pad hb_pad hc_pad hd_pad\n"
                f"  rw [{prefix}_unique_stop] at hstop\n"
                "  have unique := List.mem_singleton.mp hstop\n"
                f"  exact ⟨unique, {', '.join(checked_options)}⟩",
            )
        )
    return result


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs,
    Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
