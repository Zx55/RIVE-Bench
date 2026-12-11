"""Bind exact chest placements and source-derived panel bounds to Lean."""

from math import cos, radians, sin
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_017_reading_room.case import CASE
from spatial_benchmark.dataset.cases.case_017_reading_room.layout import (
    FILMS,
    OPTIONS,
    ROOM_CENTERS,
    SOURCE,
    WORLDS,
    geometry as authored,
    meters,
    role_world,
)
from spatial_benchmark.dataset.cases.case_017_reading_room.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "reading_room"
STATES = {
    "base": "base",
    "twin": "omit_1",
    **{f"omit_{i}": f"omit_{i}" for i in SOURCE},
}
EDGES = ("left", "right", "near", "far")


def close(a: float, b: float) -> bool:
    return abs(a - b) < 0.001


def camera_matches(camera: Record, role: int) -> bool:
    film = FILMS[role]
    matrix = camera["matrix_world"]
    if not all(
        close(row[3], xyz)
        for row, xyz in zip(matrix[:3], meters(film.eye()), strict=True)
    ):
        return False

    a, b = radians(film.yaw), radians(film.tilt)
    right = (cos(a), sin(a), 0)
    up = (-sin(a) * cos(b), cos(a) * cos(b), sin(b))
    for index, expected in enumerate((right, up)):
        if not all(
            close(row[index], value)
            for row, value in zip(matrix[:3], expected, strict=True)
        ):
            return False
    return True


def check_geometry(geometry: Record, rendered: Record) -> list[str]:
    if (
        geometry != authored()
        or rendered["authored_layout"] != geometry
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("The native scene differs from the authored reading room.")
    rows = rendered["captures"]
    index = {(row["variant"], row["view"]): row for row in rows}
    expected = {(c.variant, c.view.id) for c in CASE.captures("dressed")}
    if index.keys() != expected or len(rows) != len(index):
        raise ValueError("The scene is missing an expected capture.")
    if (
        not rendered["physical_clearances"]
        or min(rendered["physical_clearances"].values()) <= 0
    ):
        raise ValueError("Invalid furniture, organizer or motion clearance.")

    for (variant, identifier), row in index.items():
        role, key = role_world(variant, identifier)
        seen = row["findings"]
        base_camera = index["base", role]["camera"]
        if (seen["role"], seen["world"], seen["answer"]) != (
            role,
            key,
            WORLDS[key].verdict(),
        ):
            raise ValueError("Incorrect role, world or checked query.")
        if row["camera"]["matrix_world"] != base_camera[
            "matrix_world"
        ] or not camera_matches(row["camera"], role):
            raise ValueError("A matched physical camera moved.")
        if role == 1 and (
            len(seen["open"]["rim_centers_px"]) != 4
            or not seen["open"]["toy_base_center_px"]
        ):
            raise ValueError("The open chest lost either registration or toy support.")
        if role == 2 and (
            seen["complete_panel_crop_margin_px"] < 8
            or seen["toy_under_lid"] is not True
            or len(seen["runner_faces_px"]) != 2
        ):
            raise ValueError(
                "The transfer capture leaks a later role or loses a runner."
            )
        if role == 3 and (
            seen["complete_panel_cover_margin_mm"] < 50
            or seen["toy_under_lid"] is not True
            or len(seen["parked"]) != 2
            or len(seen["floor_studs_px"]) != 4
        ):
            raise ValueError("The parked capture leaks the concealed floor or toy.")
        if role == 4 and (
            set(seen["panel_surface_witnesses_px"]) != set(OPTIONS)
            or len(seen["floor_studs_px"]) != 4
        ):
            raise ValueError("One final floor landmark or candidate is missing.")
    return [
        "Signed rigid chest poses fit the reading alcoves and all four physically valid controls.",
        "Top-mounted hardware, closed toy visibility, runner fabrics and floor inlays satisfy the checked camera witnesses.",
        "Transfer clipping excludes the full floor panel volumes, and parked opaque chest footprints cover every panel.",
    ]


def labels(rendered: Record) -> dict[str, str]:
    return {
        key: rendered["authored_layout"]["worlds"][STATES[key]]["answer"]
        for key in VARIANTS
    }


def parenthesize(*values: object) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def point(coords: list[int] | tuple[int, ...]) -> str:
    return parenthesize(*coords)


def indexed(values: dict[str, str]) -> str:
    return (
        "(fun "
        + " ".join(f"| .{key.lower()} => {value}" for key, value in values.items())
        + ")"
    )


def boolean(value: bool) -> str:
    return "true" if value else "false"


def pose(center: tuple[float, float], sign: int) -> str:
    return parenthesize(point(tuple(round(2 * x) for x in center)), boolean(sign == -1))


def world_definition(row: Record) -> str:
    west, east = row["settled_pose_directions"]
    return parenthesize(
        boolean(row["selected_runner"] == 1),
        point([round(2 * x) for x in row["toy_xy_mm"]]),
        pose(ROOM_CENTERS[0], west),
        pose(ROOM_CENTERS[1], east),
        indexed(
            {key: parenthesize(*part) for key, part in row["floor_panels_mm"].items()}
        ),
    )


def source_definition(row: Record) -> str:
    return parenthesize(
        boolean(row["branch"] == 1),
        boolean(row["sign"] == -1),
        parenthesize(*(interval(part) for part in row["offset_half_mm"])),
        parenthesize(*(interval(part) for part in row["center_half_mm"])),
        indexed(
            {
                key: parenthesize(*(interval(edges[tag]) for tag in EDGES))
                for key, edges in row["panel_edges_half_mm"].items()
            }
        ),
    )


def world_proofs(
    geometry: Record, archived: dict[str, str], reading: Record
) -> list[str]:
    statements = [
        "open ReadingRoom",
        "#print axioms ReadingRoom.transported",
        "#print axioms ReadingRoom.enclosed",
        "#print axioms ReadingRoom.excluded",
    ]
    for key, name in STATES.items():
        row = geometry["worlds"][name]
        answer = row["answer"]
        source = reading["readings"][key]
        if source["answer"] != answer or (key in VARIANTS and answer != archived[key]):
            raise ValueError("The source and authored option disagree.")
        if (source["branch"], source["sign"]) != (
            row["selected_runner"],
            row["settled_pose_directions"][row["selected_runner"]],
        ):
            raise ValueError("RGB registered an incorrect selected chassis.")

        stem = f"{PREFIX}_{key}"
        w = f"{stem}_world"
        statements.append(f"def {w} : World := {world_definition(row)}")
        verdicts = []
        exactly = []
        for slot in OPTIONS:
            part = f"inside (target {w}) ({w}.panel .{slot.lower()})"
            expression = part if slot == answer else f"¬ ({part})"
            exactly.append(f"{stem}_exact_{slot.lower()}")
            verdicts.append(expression)
            statements.append(
                theorem(f"{stem}_exact_{slot.lower()}", expression, "by decide")
            )
        statements.append(
            theorem(f"{stem}_gt", " ∧ ".join(verdicts), parenthesize(*exactly))
        )
    return statements


def source_proofs(
    options: dict[str, str], _archived: dict[str, str], reading: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The public options differ from the verified floor panels.")
    result = []
    for key in STATES:
        row = reading["readings"][key]
        answer = row["answer"]
        stem = f"{PREFIX}_{key}"
        facts, world = f"{stem}_seen", f"{stem}_world"
        result += [
            f"def {facts} : Seen := {source_definition(row)}",
            theorem(
                f"{stem}_compatible",
                f"admits {facts} {world}",
                "by\n  refine ⟨rfl, rfl, by decide, by decide, ?_⟩\n  intro panel\n  cases panel <;> decide",
            ),
            theorem(
                f"{stem}_nonempty",
                f"∃ w : World, admits {facts} w",
                parenthesize(world, f"{stem}_compatible"),
            ),
        ]
        for slot in OPTIONS:
            part = f"inside (target w) (w.panel .{slot.lower()})"
            expression = part if slot == answer else f"¬ ({part})"
            apply = "enclosed" if slot == answer else "excluded"
            result.append(
                theorem(
                    option_name(stem, slot),
                    f"∀ w : World, admits {facts} w → {expression}",
                    f"fun w h => {apply} {facts} w h .{slot.lower()} (by decide)",
                )
            )
        result.append(
            theorem(
                f"{stem}_source",
                f"∀ w : World, admits {facts} w → inside (target w) (w.panel .{answer.lower()})",
                option_name(stem, answer),
            )
        )

    base = reading["readings"]["base"]["answer"].lower()
    for role in SOURCE:
        stem = f"{PREFIX}_omit_{role}"
        result.append(
            theorem(
                f"{stem}_rejects_original",
                f"¬ inside (target {stem}_world) ({stem}_world.panel .{base})",
                f"{stem}_exact_{base}",
            )
        )
    return result


RECIPE = Recipe(
    CASE.query,
    PREFIX,
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
