"""Source surveys for a translating carriage with an indexed turning bracket."""

from math import pi

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    BLACK,
    BLUE,
    COLORS,
    IRON,
    TEAL,
    WOOD,
    arrow,
    gear,
    offcut,
    rail,
    tag,
)

CASE_ID = "rack_tilt_carriage"
TITLE = "Rack-driven tilt carriage"
QUERY = CASE_ID
QUESTION = (
    "Push the marked inspection carriage to its stop. At which lettered stations does "
    "the bracket tip pass above the brass height gauge? Select all that apply. One or "
    "more may be correct."
)
OPTIONS = {a: f"Station {a}" for a in "ABCD"}
FIELDS = ("selection", "bracket", "travel", "height", *"ABCD")
BASE = dict(zip(FIELDS, (1, 12, 24, 6, 3, 8, 34, 40), strict=True))
TWIN = BASE | {"selection": 2}
CONTROLS = {
    "quarter_turn": (TWIN, "C"),
    "move_a_into_window": (BASE | {"A": 12}, "ABCD"),
    "move_d_out_of_window": (BASE | {"D": 45}, "BC"),
}


def smaller_than_radical(signed: int, square: int) -> bool:
    return signed <= 0 or signed * signed < square


def answer(state: dict[str, int]) -> str:
    teeth = 48 * state["selection"]
    bracket = state["bracket"]
    height = state["height"]
    travel = state["travel"]
    if not (bracket == 2 * height and (2 * travel == teeth or 4 * travel == teeth)):
        raise ValueError("Rack phase and projection reduction need a supported regime.")
    rise = teeth // 12
    square = bracket * bracket - height * height
    return "".join(
        a
        for a in "ABCD"
        if smaller_than_radical(rise - (state[a] - 12), square)
        and (
            smaller_than_radical((state[a] - 12) - 5 * rise, square)
            if 2 * travel == teeth
            else state[a] - 12 <= travel
        )
    )


def motion_head(state: dict[str, int]) -> Plate:
    plate = Plate("Installed pinion meshed with the fixed rack", 22, 18)
    tag(plate, (0, 7.92), "INSPECTION CARRIAGE / START", size=0.62)
    plate.rect((0, 0.5), (18.9, 12.66), ALLOY, depth=0.14, z=0.09)
    step = 0.33
    teeth = 48 * state["selection"]
    radius = teeth * step / (2 * pi)
    axle_x, axle_y = 1.5, 1.4
    gear(plate, (axle_x, axle_y), teeth, radius, color=IRON, keyed=True)
    guide_y = axle_y - 1.02 * radius
    plate.rect((axle_x - 0.5, guide_y - 0.22), (14.5, 0.40), BLACK, depth=0.18, z=0.36)
    for index in range(43):
        x = axle_x - 7.42 + step * index
        plate.rect((x, guide_y + 0.07), (0.13, 0.23), BLACK, depth=0.12, z=0.37)
    tag(plate, (axle_x + 5.15, 6.82), f"{teeth} TOOTH PINION", size=0.39, z=0.59)
    left = axle_x - step * state["bracket"]
    plate.strip((left, axle_y), (axle_x, axle_y), BLUE, width=0.28, z=0.62)
    plate.disk((axle_x, axle_y), 0.35, BRASS, z=0.65)
    plate.disk((left, axle_y), 0.24, TEAL, z=0.65)
    ruler = Axis("working_radius", "x", left, 5.78, step, 20)
    ruler.draw(plate, z=0.56)
    ruler.read(plate, "bracket", state["bracket"], 5.23, TEAL, z=0.66)
    plate.strip((left, axle_y + 0.36), (left, 5.53), CREAM, width=0.035, z=0.57)
    plate.strip((axle_x, axle_y + 0.36), (axle_x, 5.39), CREAM, width=0.035, z=0.57)
    tag(plate, (left + 1.94, 6.39), "BRACKET REACH", size=0.38, z=0.60)
    arrow(
        plate, (left - 0.29, axle_y + 0.15), (left - 0.29, axle_y + 1.60), TEAL, z=0.67
    )
    rail(
        plate,
        "wheel_id",
        -7.06,
        (("selection", state["selection"], TEAL),),
        label="STAMP",
        start=-4.8,
        pitch=3.60,
        count=3,
    )
    for index in (1, 2):
        tag(plate, (-4.8 + index * 3.60, -7.85), str(48 * index) + "T", size=0.39)
    return plate


def carriage_stroke(state: dict[str, int]) -> Plate:
    plate = Plate("Physical carriage travel and its two keyed limits", 18, 10)
    tag(plate, (0, 3.75), "CARRIAGE TRAVEL", size=0.57)
    plate.rect((0, -0.05), (15.3, 5.1), WOOD, depth=0.27, z=0.20)
    axis = Axis("stroke", "x", -6.12, -0.15, 0.46, 28)
    axis.draw(plate, z=0.48)
    start = axis.point(0)[0]
    finish = axis.point(state["travel"])[0]
    plate.rect((start, 0.52), (0.65, 0.85), BLUE, depth=0.24, z=0.44)
    plate.rect((finish, 0.52), (0.60, 0.58), IRON, depth=0.22, z=0.45)
    axis.read(plate, "travel", state["travel"], 0.51, TEAL, z=0.61)
    tag(plate, (start, 1.45), "START AXLE", size=0.37, z=0.63)
    tag(plate, (finish, 1.45), "STOP", size=0.39, z=0.63)
    arrow(plate, (start + 0.17, -0.78), (start + 3.44, -0.78), BRASS, z=0.51)
    return plate


def stations(state: dict[str, int]) -> Plate:
    plate = Plate("Station panels alongside the brass height gauge", 21, 12)
    tag(plate, (0, 4.94), "LETTERED STATION PLANES", size=0.61)
    plate.rect((0, 0.27), (18.40, 7.98), ALLOY, depth=0.25, z=0.19)
    px = Axis("stations", "x", -7.65, -2.97, 0.33, 50)
    hz = Axis("height", "y", -1.86, -8.81, 0.33, 12)
    px.draw(plate, z=0.47)
    hz.draw(plate, z=0.47)
    h = hz.point(state["height"])[1]
    plate.strip((-8.36, h), (8.59, h), BRASS, width=0.13, z=0.52)
    hz.read(plate, "height", state["height"], -8.34, BRASS, z=0.58)
    tag(plate, (0.2, h + 1.87), "BRASS HEIGHT GAUGE / REAR PLANE", size=0.35, z=0.58)
    tag(plate, (px.point(12)[0], -3.73), "START AXLE", size=0.34, z=0.50)
    for i, a in enumerate("ABCD"):
        x = px.point(state[a])[0]
        plate.rect((x, -2.00), (0.36, 0.44), COLORS[i], depth=0.23, z=0.46)
        plate.strip((x, -1.73), (x, h - 0.25), COLORS[i], width=0.052, z=0.40)
        px.read(plate, a, state[a], -2.0, COLORS[i], z=0.65)
        tag(plate, (x, -2.55), a, size=0.43, z=0.66)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda name: [
            motion_head(worlds[name]),
            carriage_stroke(worlds[name]),
            stations(worlds[name]),
            offcut(
                "Detached marking rail with different mount ears", "notch", color=BLUE
            ),
        ],
        answer,
    )
