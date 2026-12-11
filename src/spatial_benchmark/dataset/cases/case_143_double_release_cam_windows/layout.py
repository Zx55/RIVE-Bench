"""Indexed working geometry and its independent photographed datums."""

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
    AMBER,
    RED,
    TEAL,
    offcut,
    rail,
    tag,
)

CASE_ID = "double_release_cam_windows"
TITLE = "Two release windows"
QUERY = CASE_ID
QUESTION = (
    "In which setups is the release free on exactly two separate occasions before the handle stops?"
    + " Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Setup {letter}" for letter in "ABCD"}

FIELDS = ("peak", "stop", *(a + p for a in "ABCD" for p in ("lo", "hi", "in", "out")))
BASE = dict(
    zip(
        FIELDS,
        (12, 22, 4, 8, 2, 22, 4, 14, 0, 22, 8, 10, 12, 22, 6, 10, 4, 22),
        strict=True,
    )
)
TWIN = BASE | {"stop": 15}
CONTROLS = {
    "shorter_stop": (TWIN, "D"),
    "lower_peak": (BASE | {"peak": 10}, "A"),
    "uncapped_early_c": (BASE | {"Cin": 0}, "ACD"),
}


def answer(state: dict[str, int]) -> str:
    k, stop = state["peak"], state["stop"]
    result = []
    for a in "ABCD":
        lo, hi, start, end = [state[a + p] for p in ("lo", "hi", "in", "out")]
        first = max(start, lo, 0) < min(end, hi, stop, k)
        second = max(start, 2 * k - hi, k) < min(end, 2 * k - lo, stop)
        if first and second and hi < k:
            result.append(a)
    return "".join(result)


def cam(state: dict[str, int]) -> Plate:
    plate = Plate("Mounted cam rail with rising and falling guide", 18, 12)
    tag(plate, (0, 5), "INSTALLED CAM GUIDE", size=0.55)
    x, y = -5.9, -2.84
    p = 0.49
    k = state["peak"]
    plate.rect((0.15, 0.47), (13.6, 7.6), ALLOY, depth=0.18, z=0.18)
    hx = Axis("pos", "x", x, y - 0.53, p, 24)
    vy = Axis("h", "y", y, x - 0.45, p, 14)
    hx.draw(plate, z=0.33)
    vy.draw(plate, z=0.33)
    crest = (x + k * p, y + k * p)
    plate.strip((x, y), crest, BRASS, width=0.28, z=0.36)
    plate.strip(crest, (x + 2 * k * p, y), BRASS, width=0.28, z=0.36)
    vy.read(plate, "peak", k, crest[0], RED, z=0.44)
    tag(plate, (x, -3.7), "START", size=0.34)
    tag(plate, (0, -4.63), "HANDLE TRAVEL", size=0.34)
    tag(plate, (-7.65, -0.1), "LIFT", size=0.34)
    return plate


def masks(state: dict[str, int]) -> Plate:
    plate = Plate("Four mounted collars and shield slots", 20, 16)
    tag(plate, (0, 6.9), "COLLAR HEIGHT / SHIELD TRAVEL", size=0.50)
    for i, a in enumerate("ABCD"):
        y = 5.18 - i * 3.37
        for offset, pair in ((0, ("lo", "hi")), (-1.30, ("in", "out"))):
            low, high = [state[a + k] for k in pair]
            pitch = 0.54
            left = -5.7
            rail(
                plate,
                a + pair[0],
                y + offset,
                tuple(
                    (a + k, state[a + k], col)
                    for k, col in zip(pair, (TEAL, AMBER), strict=True)
                ),
                label="",
                start=left,
                pitch=pitch,
                count=24,
            )
            plate.strip(
                (left + low * pitch, y + offset + 0.36),
                (left + high * pitch, y + offset + 0.55),
                CREAM,
                width=0.12,
                z=0.244,
            )
            tag(
                plate,
                (-7.22, y + offset),
                f"{a}  {'LIFT' if offset == 0 else 'TRAVEL'}",
                size=0.30,
            )
    return plate


def stop(state: dict[str, int]) -> Plate:
    plate = Plate("Actual keyed handle hard stop", 17, 9)
    tag(plate, (0, 3.0), "KEYED HANDLE STOP", size=0.56)
    axis = Axis("stroke", "x", -6.05, -0.31, 0.5, 24)
    axis.draw(plate, z=0.40)
    x, y = axis.point(state["stop"], 0.47)
    plate.rect((x, y), (0.65, 0.67), BRASS, depth=0.28, z=0.42)
    axis.read(plate, "stop", state["stop"], y, TEAL, z=0.56)
    tag(plate, (-6, -1.22), "START", size=0.31)
    tag(plate, (x, 1.2), "STOP", size=0.32)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda v: [
            cam(worlds[v]),
            masks(worlds[v]),
            stop(worlds[v]),
            offcut(
                "Nearby single-slope spare collar without the keyed follower",
                "gear_cover",
                color=AMBER,
            ),
        ],
        answer,
    )
