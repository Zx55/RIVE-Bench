"""Two opposed contact followers independently index a pocket drum."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    BLACK,
    BLUE,
    COLORS,
    IRON,
    RED,
    TEAL,
    WOOD,
    arrow,
    gear,
    rail,
    tag,
)

CASE_ID = "reversing_seed_dispenser"
TITLE = "Reversing seed dispenser"
QUERY = "two_indexed_cam_contacts_and_chute_mouth_registration"
QUESTION = (
    "Turn the handle to its stop. Which pockets then line up with their fixed "
    "chutes? Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Pocket {k}" for k in "ABCD"}
NAMES = (
    *(f"f{k}" for k in range(4)),
    *(f"r{k}" for k in range(4)),
    *(k + "p" for k in "ABCD"),
    *(k + "c" for k in "ABCD"),
)
BASE = dict(zip(NAMES, (1, 0, 1, 1, 0, 1, 0, 0, 0, 1, 3, 5, 1, 3, 5, 1), strict=True))
TWIN = BASE | {"f3": 0}

CONTROLS = {
    "skip_fourth_forward_contact": (TWIN, "A"),
    "extra_return_contact": (BASE | {"r0": 1}, "A"),
    "earlier_a_start": (BASE | {"Ap": 5}, "ABCD"),
    "seed_mouth_a_turns": (BASE | {"Ac": 2}, "ABCD"),
}


def answer(s: dict[str, int]) -> str:
    advance = sum(s[f"f{k}"] - s[f"r{k}"] for k in range(4))
    return "".join(k for k in "ABCD" if (s[k + "p"] + advance) % 6 == s[k + "c"])


def programs(s: dict[str, int], reverse: bool) -> Plate:
    description = (
        "Reverse pawl at the four driver stops"
        if reverse
        else "Forward cam bar and the four driver stops"
    )
    plate = Plate(description, 17, 10)
    role = "r" if reverse else "f"
    color = RED if reverse else BLUE
    sign = 1 if reverse else -1
    plate.rect((-0.2, 1.48 * sign), (13.85, 0.52), IRON, depth=0.35, z=0.29)
    for i in range(4):
        x = -5.6 + i * 3.55
        active = s[role + str(i)]
        plate.rect((x, 2.50 * sign), (1.52, 0.55), WOOD, depth=0.30, z=0.33)
        if active:
            plate.rect((x, 1.92 * sign), (0.55, 0.98), color, depth=0.27, z=0.36)
        plate.disk((x, 2.99 * sign), 0.20, BLACK, z=0.37)
        plate.strip(
            (x - 0.66, 3.36 * sign), (x - 0.15, 2.20 * sign), BRASS, width=0.11, z=0.41
        )
        tag(plate, (x, 3.69 * sign), str(i + 1), size=0.48)
        rail(
            plate,
            role + str(i),
            -1.29 * sign,
            ((role + str(i), active, color),),
            label="",
            start=x - 0.40,
            pitch=1.26,
            count=1,
        )
    tag(
        plate,
        (0.01, -3.77 * sign),
        "RETURN PASS: −1 PER CONTACT" if reverse else "DRIVE PASS: +1 PER CONTACT",
        size=0.45,
    )
    arrow(plate, (-5.62, -2.66 * sign), (5.71, -2.66 * sign), color)
    tag(plate, (5.39, -3.12 * sign), "STOP 4", size=0.32)
    if reverse:
        tag(plate, (0, 0.28), "AFTER THE DRIVE PASS AT EACH STOP", size=0.34)
    else:
        tag(plate, (0, -0.28), "BEFORE THE RETURN PASS AT EACH STOP", size=0.34)
    return plate


def indexpos(center: tuple[float, float], index: int) -> tuple[float, float]:
    angle = index * pi / 3
    return center[0] + 0.74 * sin(angle), center[1] + 0.74 * cos(angle)


def rotor(s: dict[str, int], fixed: bool) -> Plate:
    title = (
        "Fixed chute head opening for each axial lane"
        if fixed
        else "Separate rotor pockets in their initial indexed positions"
    )
    plate = Plate(title, 17, 10)
    for j, k in enumerate("ABCD"):
        x = -5.56 + 3.65 * j
        color = COLORS[j]
        center = (x, 0.98)
        key = k + ("c" if fixed else "p")
        plate.disk(center, 1.40, IRON if fixed else ALLOY, z=0.25)
        plate.disk(center, 0.29, BLACK, z=0.33)
        for p in range(6):
            plate.disk(indexpos(center, p), 0.094, CREAM, z=0.34)
        plate.disk(indexpos(center, s[key]), 0.25, BLACK, z=0.385)
        plate.disk(indexpos(center, s[key]), 0.14, color, z=0.423)
        plate.rect((x, 2.15), (0.27, 0.33), BRASS, z=0.36)
        tag(plate, (x, 3.01), f"{k}  CHUTE" if fixed else f"{k}  POCKET", size=0.46)
        rail(
            plate,
            key,
            -2.39,
            ((key, s[key], color),),
            label="",
            start=x - 1.28,
            pitch=0.47,
            count=5,
        )
    for y in (0.98, -3.49):
        plate.strip((-7.21, y), (7.42, y), TEAL, width=0.090, z=0.189)
    caption = "FIXED CHUTES" if fixed else "ROTOR START  /  CLOCKWISE POSITIVE"
    tag(plate, (0.0, -3.96), caption, size=0.43)
    return plate


def dummy_follower() -> Plate:
    plate = Plate("Neighboring smooth follower and its separate cover", 14, 9)
    gear(plate, (-3.14, -0.54), 14, 1.31, color=IRON)
    plate.rect((0.15, 0.01), (0.53, 5.75), BLACK, depth=0.45, z=0.28)
    plate.disk((2.62, -0.54), 1.52, TEAL, z=0.27)
    plate.disk((2.62, -0.54), 0.35, BLACK, z=0.58)
    plate.strip((2.62, -0.54), (5.26, 1.54), BRASS, width=0.22, z=0.61)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            programs(worlds[v], False),
            programs(worlds[v], True),
            rotor(worlds[v], False),
            rotor(worlds[v], True),
            dummy_follower(),
        ],
        answer,
    )
