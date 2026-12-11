"""Mounted passage, trolley approaches, and the common release shaft."""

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
    key,
    register,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, Point2

UPPER = (59, 123, 162)
LOWER = (162, 113, 57)


def read(field: str, label: str, role: Role) -> RegisterReading:
    return RegisterReading(field, label, role)


def opposed_insert(plate: Plate, state: dict[str, int], anchor: Point2) -> None:
    x, y = anchor
    for half, pos in (("INSTALLED RAIL", -2.95), ("REAR FACE", 2.95)):
        plate.rect((x + pos, y), (4.7, 0.68), METAL, depth=0.26, z=0.46)
        plate.label((x + pos, y + 0.76), half, size=0.29)
        for i in range(4):
            xi = x + pos + (i - 1.5) * 0.8
            key(plate, (xi, y), "square", scale=0.61)
            k = 3 - i if half == "REAR FACE" else i
            plate.label((xi, y - 0.53), str(k), size=0.23)
    plate.disk((x - 2.95 + (state["mount"] - 1.5) * 0.8, y + 0.51), 0.105, STUD, z=0.74)
    direction(plate, (x - 1.07, y + 0.54), (x - 0.26, y + 0.54))
    direction(plate, (x + 1.07, y + 0.54), (x + 0.26, y + 0.54))


def passage_bars(plate: Plate, state: dict[str, int], anchor: Point2) -> None:
    x, y = anchor
    for i in range(4):
        p = x + (i - 1.5) * 2.05
        ht = 0.17 * state[f"head{i}"]
        plate.rect((p, y - 0.66), (1.33, 0.14), DARK, depth=0.18, z=0.45)
        for side in (-1, 1):
            plate.rect(
                (p + side * 0.58, y - 0.60 + ht / 2),
                (0.13, ht),
                METAL,
                depth=0.18,
                z=0.54,
            )
        plate.rect((p, y - 0.60 + ht), (1.37, 0.16), BRONZE, depth=0.20, z=0.62)
        plate.label((p, y - 0.94), str(i), size=0.24)


def shared_track(plate: Plate, state: dict[str, int], anchor: Point2) -> None:
    x, y = anchor
    half_span = state["lane_span"] * 0.61
    plate.rect((x, y), (11, 0.53), METAL, depth=0.23, z=0.48)
    plate.rect((x, y), (2 * half_span, 0.50), DARK, depth=0.20, z=0.53)
    for side in (-1, 1):
        plate.rect(
            (x, y + side * 0.31),
            (2 * half_span + 0.21, 0.13),
            BRONZE,
            depth=0.25,
            z=0.58,
        )
        plate.rect((x + side * half_span, y), (0.079, 0.73), STUD, depth=0.09, z=0.61)
    body = state["truck_span"] * 1.22
    plate.rect((x - 2.73, y), (body, 0.41), UPPER, depth=0.29, z=0.70)
    plate.rect((x + 2.73, y), (body, 0.41), LOWER, depth=0.29, z=0.70)
    direction(plate, (x - 3.51, y + 0.56), (x - 1.82, y + 0.56))
    direction(plate, (x + 3.51, y + 0.56), (x + 1.82, y + 0.56))
    plate.label((x, y + 1.02), "SINGLE WIDTH / SAME RAIL HEIGHT", size=0.28)
    plate.label(
        (x, y - 0.69), "OPPOSITE DIRECTIONS / NO STOP OR PASSING INSIDE", size=0.24
    )


def fitted_cam(plate: Plate, state: dict[str, int], anchor: Point2) -> None:
    x, y = anchor
    gear_face(plate, (x - 4.14, y + 0.10), 0.74, 12)
    plate.label((x - 4.12, y - 0.99), "UPPER DRIVE", size=0.29)
    plate.rect((x + 0.58, y), (6.9, 0.73), METAL, depth=0.27, z=0.42)
    plate.rect((x + 0.58, y), (6.7, 0.28), DARK, depth=0.21, z=0.56)
    origin = x - 1.97
    for i in range(7):
        xx = origin + i * 0.80
        plate.rect((xx, y - 0.36), (0.026, 0.22), STUD, depth=0.035, z=0.58)
        if i in (0, 6):
            key(plate, (xx, y), "fork", scale=0.85)
            plate.label((xx, y - 0.69), str(i), size=0.31)
    actual = origin + state["lower_release"] * 0.80
    plate.rect((actual, y + 0.19), (0.32, 0.80), LOWER, depth=0.31, z=0.72)
    plate.disk((actual, y + 0.45), 0.102, STUD, z=0.86)
    plate.label((x + 0.54, y + 1.01), "LOWER RELEASE DOG / FITTED PIN", size=0.32)


def observations(state: dict[str, int]) -> list[Plate]:
    groups = (
        (
            "Upper routes and installed passage numbers",
            tuple(
                read(letter + "north", f"{letter} UPPER PASSAGE", "sled")
                for letter in "ABCD"
            ),
            "UPPER IS ALREADY READ FROM THE INSTALLED FACE",
            None,
        ),
        (
            "Lower keyed opposite face",
            (
                *(
                    read(letter + "south", f"{letter} LOWER LOCAL INDEX", "sled")
                    for letter in "ABCD"
                ),
                read("mount", "INSTALLED INDEX FACING LOCAL ZERO", "wall"),
            ),
            "LOWER INSERT NUMBERS RUN BACKWARD IN THE INSTALLED FRAME",
            opposed_insert,
        ),
        (
            "Passage head bars and trolley heights",
            (
                *(read(f"head{i}", f"PASSAGE {i} HEAD BAR", "wall") for i in range(4)),
                read("trucknorth", "UPPER TROLLEY HEIGHT", "sled"),
                read("trucksouth", "LOWER TROLLEY HEIGHT", "sled"),
            ),
            "ALL HEIGHTS FROM THEIR LOCAL RUNNING RAIL",
            passage_bars,
        ),
        (
            "Raised lower cradle and transfer lips",
            (
                *(
                    read(letter + name, f"{letter} {label}", role)
                    for letter in "ABCD"
                    for name, label, role in (
                        ("lower", "LOWER TOP BEFORE RISE", "sled"),
                        ("landing", "TRANSFER LIP", "wall"),
                    )
                ),
                read("rise", "COMMON CRADLE RISE", "gear"),
            ),
            "LOWER LOAD RISES SEPARATELY AT THE TRANSFER",
            None,
        ),
        (
            "Trolley noses and shared passage geometry",
            (
                *(
                    read(letter + name, f"{letter} {label}", "sled")
                    for letter in "ABCD"
                    for name, label in (
                        ("upper_run", "UPPER NOSE TO PORTAL"),
                        ("lower_run", "LOWER NOSE TO PORTAL"),
                    )
                ),
                read("lane_span", "NARROW SECTION LENGTH", "wall"),
                read("truck_span", "BOTH TROLLEYS' NOSE-TO-TAIL LENGTH", "collar"),
            ),
            "BOTH DRIVES RUN ONE GRID UNIT PER TICK AT FIXED SPEED",
            shared_track,
        ),
        (
            "Fitted lower release",
            (
                read(
                    "lower_release",
                    "ENGAGED LOWER RELEASE / TICKS AFTER UPPER START",
                    "gear",
                ),
            ),
            "THE FITTED DOG, NOT THE EMPTY SEAT, STARTS THE LOWER DRIVE",
            fitted_cam,
        ),
    )
    plates = [
        register(
            title,
            readings,
            state,
            {r.key: (-1, max(8, state[r.key] + 2)) for r in readings},
            note=note,
            theme=index,
            illustration=illustration,
        )
        for index, (title, readings, note, illustration) in enumerate(groups)
    ]
    plates.append(
        foil(
            "Detached service test cart",
            identity="THREE-PIN BENCH FITTING",
            shape="triple",
            span=8.8,
            offsets=(-2.4, 0.8, 2.7),
            theme=2,
        )
    )
    return plates
