"""Photograph keyed stops, the common track datum, and the fitted beam."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.mechanical_register import (
    BRONZE,
    DARK,
    METAL,
    STUD,
    RegisterReading,
    Role,
    direction,
    foil,
    gear_face,
    register,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    Plate,
    Point2,
)


def ring(center: Point2, radius: float, index: float) -> Point2:
    angle = pi / 2 - index * pi / 3
    return center[0] + radius * cos(angle), center[1] + radius * sin(angle)


def draw_ring(plate: Plate, center: Point2, radius: float) -> None:
    plate.disk(center, radius + 0.23, DARK, z=0.55)
    plate.disk(center, radius - 0.08, METAL, z=0.61)
    plate.disk(center, radius - 0.33, DARK, z=0.66)
    for index in range(6):
        plate.disk(ring(center, radius - 0.16, index), 0.038, STUD, z=0.71)
        plate.label(ring(center, radius + 0.43, index), str(index), size=0.28, z=0.76)


def fixed_beam(plate: Plate, state: dict[str, int], anchor: Point2) -> None:
    x, y = anchor
    center = x - 3.30, y
    start = state["beam_sector"]
    draw_ring(plate, center, 0.97)

    # Seat a narrow radial shoe across the entire carried annulus. The shoe
    # center is strictly between neighboring stops in the same CW register.
    for index in range(-2, 3):
        angle = start + 0.5 + 0.052 * index
        plate.strip(
            ring(center, 0.44, angle),
            ring(center, 1.31, angle),
            BRONZE,
            width=0.06,
            z=0.79,
        )
    # The fastening bolt is outside the swept annulus on the fixed backing plate.
    anchor_point = ring(center, 1.37, start + 0.5)
    plate.disk(anchor_point, 0.09, DARK, z=0.80)
    plate.disk(anchor_point, 0.037, STUD, z=0.85)
    plate.label((x + 2.13, y + 0.66), "FIXED SHOE ACROSS ROTATING TRACK", size=0.24)
    plate.label((x + 2.13, y + 0.19), "BETWEEN TWO DETENTS", size=0.26)
    plate.label((x + 2.13, y - 0.28), "READ FIRST DETENT CLOCKWISE", size=0.23)
    direction(plate, (x + 0.80, y - 0.68), (x + 3.35, y - 0.68))


def active_gate(plate: Plate, state: dict[str, int], anchor: Point2) -> None:
    x, y = anchor
    center = x - 3.30, y
    draw_ring(plate, center, 0.97)
    for index in (state["bay"], state["bay"] + 1):
        p = ring(center, 0.79, index)
        plate.disk(p, 0.12, (85, 164, 107), z=0.75)
    plate.label((x + 1.62, y + 0.45), "TWO DETENTS INSIDE BAY", size=0.27)
    plate.label((x + 1.62, y - 0.35), "SAME DECK DATUM THROUGHOUT TRAVEL", size=0.23)


def opposing_keys(plate: Plate, _state: dict[str, int], anchor: Point2) -> None:
    x, y = anchor
    gear_face(plate, (x - 2.5, y), 0.71, 12)
    gear_face(plate, (x + 2.5, y), 0.71, 12)
    plate.label((x - 2.5, y + 0.98), "DRUM FACE", size=0.26)
    plate.label((x + 2.5, y + 0.98), "BACK OF LOAD", size=0.26)
    direction(plate, (x - 1.35, y), (x - 0.22, y))
    direction(plate, (x + 1.35, y), (x + 0.22, y))


def stack_measure(plate: Plate, _state: dict[str, int], anchor: Point2) -> None:
    x, y = anchor
    plate.rect((x - 3.5, y), (2.55, 0.19), DARK, depth=0.21, z=0.42)
    plate.rect((x - 3.5, y + 0.36), (0.72, 0.60), BRONZE, depth=0.25, z=0.53)
    plate.rect((x - 3.5, y + 0.82), (2.55, 0.20), METAL, depth=0.24, z=0.55)
    plate.label((x + 1.6, y + 0.65), "LINTEL FROM RIG DATUM", size=0.26)
    plate.label((x + 1.6, y + 0.07), "STACK FROM DECK TOP", size=0.26)


def observations(state: dict[str, int]) -> list[Plate]:
    def row(field: str, caption: str, role: Role) -> RegisterReading:
        return RegisterReading(field, caption, role)

    groups = (
        (
            "Drum mouths and stopping pitch",
            tuple(
                row(letter + name, f"{letter} {label}", role)
                for letter in "ABCD"
                for name, label, role in (
                    ("entry", "LOCAL ENTRY", "gear"),
                    ("pitch", "FORWARD DETENTS", "stop"),
                )
            ),
            "DRUM MOVES CLOCKWISE BY THE MARKED PITCH",
            None,
        ),
        (
            "Opposite-face loaded keys",
            (
                *(
                    row(letter + "cargo", f"{letter} LOCAL KEY", "gear")
                    for letter in "ABCD"
                ),
                row("face", "OPPOSED FACE INDEX", "gear"),
                row("offset", "DRUM FRAME OFFSET", "collar"),
                row("lock", "REQUIRED CLOCKWISE LATCH GAP", "stop"),
            ),
            "LATCH GAP FROM INSTALLED LOAD KEY TO INSTALLED MOUTH",
            opposing_keys,
        ),
        (
            "Active bay and raised deck",
            (
                row("bay", "FIRST OPEN DETENT", "stop"),
                row("floor", "COMMON DRIVE DECK HEIGHT", "wall"),
            ),
            "COMMON DATUM AT DRIVE TRACK AND EXIT",
            active_gate,
        ),
        (
            "Load stacks and bay lintels",
            tuple(
                row(letter + name, f"{letter} {label}", role)
                for letter in "ABCD"
                for name, label, role in (
                    ("stack", "STACK", "sled"),
                    ("roof", "DESTINATION LINTEL", "wall"),
                )
            ),
            "CLEAR THE LINTEL WITH THE LOAD ON THE RAISED DECK",
            stack_measure,
        ),
        (
            "Fitted radial beam",
            (
                row("beam_sector", "DETENT BEFORE BEAM (CLOCKWISE)", "gear"),
                row("beam_roof", "FIXED BEAM UNDERSIDE HEIGHT", "wall"),
            ),
            "A FIXED CROSSBEAM SPANS THE ENTIRE ROTATING TRACK MIDWAY",
            fixed_beam,
        ),
    )
    plates = [
        register(
            title,
            readings,
            state,
            {r.key: (-1, max(6, state[r.key] + 2)) for r in readings},
            theme=index,
            note=note,
            illustration=illustration,
        )
        for index, (title, readings, note, illustration) in enumerate(groups)
    ]
    plates.append(
        foil(
            "Spare segment plate",
            identity="SQUARE PAD / BENCH PRESSET",
            shape="slot",
            span=8.6,
            offsets=(-2.6, 1.4, 3.2),
            theme=1,
        )
    )
    return plates
