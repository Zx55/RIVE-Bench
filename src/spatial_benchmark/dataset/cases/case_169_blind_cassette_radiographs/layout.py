"""Three independent radiographic projections and an installed blind depth."""

from collections import Counter
from itertools import product

from spatial_benchmark.dataset.authoring.optics_survey import (
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "blind_cassette_radiographs"
TITLE = "Blind Cassette Radiographs"
DISPLAY = "ACDB"
BASE = {
    "xy1u": 1,
    "xy1v": -3,
    "xy2u": 1,
    "xy2v": 3,
    "xy3u": 5,
    "xy3v": -3,
    "xz1u": 1,
    "xz1v": 2,
    "xz2u": 1,
    "xz2v": 6,
    "xz3u": 5,
    "xz3v": 6,
    "yz1u": -3,
    "yz1v": 2,
    "yz2u": 3,
    "yz2v": 6,
    "yz3u": -3,
    "yz3v": 6,
    "entry": 0,
    "stop": 3,
    "au": -3,
    "av": 2,
    "bu": -3,
    "bv": 6,
    "cu": 3,
    "cv": 2,
    "du": 3,
    "dv": 6,
}
TWIN = BASE | {"entry": 6}
CONTROLS = {"rear_stroke": (TWIN, "ABD"), "ignore_stop": (BASE | {"stop": 6}, "D")}


def spots(s: dict[str, int], plane: str) -> list[tuple[int, int]]:
    return [(s[f"{plane}{i}u"], s[f"{plane}{i}v"]) for i in (1, 2, 3)]


def answer(s: dict[str, int]) -> str:
    xy, xz, yz = [spots(s, plane) for plane in ("xy", "xz", "yz")]
    expected_xz, expected_yz = Counter(xz), Counter(yz)
    levels = {z for _, z in xz}
    reconstructed = []
    for z_values in product(levels, repeat=3):
        cloud = [(x, y, z) for (x, y), z in zip(xy, z_values, strict=True)]
        if (
            Counter((x, z) for x, _, z in cloud) == expected_xz
            and Counter((y, z) for _, y, z in cloud) == expected_yz
        ):
            reconstructed.append(cloud)
    assert len(reconstructed) == 1
    lo, hi = sorted((s["entry"], s["stop"]))
    out = []
    for c, display in zip("abcd", DISPLAY, strict=True):
        py, pz = s[c + "u"], s[c + "v"]
        gap = min(
            max(lo - x, x - hi, 0) ** 2 + (y - py) ** 2 + (z - pz) ** 2
            for x, y, z in reconstructed[0]
        )
        if 4 * gap > 9:
            out.append(display)
    return "".join(sorted(out))


def film(s: dict[str, int], plane: str) -> Plate:
    bounds = {"xy": (-1, 7, -5, 5), "xz": (-1, 7, 0, 8), "yz": (-5, 5, 0, 8)}
    frames = {"xy": "PLAN", "xz": "SIDE", "yz": "END"}
    p = OpticalSurvey(
        f"{frames[plane]} / REGISTERED {plane.upper()} FILM",
        bounds[plane],
        theme="slate",
    )
    p.rect(
        (p.cx, p.cy),
        (p.x1 - p.x0 - 0.25, p.y1 - p.y0 - 0.36),
        (41, 54, 65),
        height=0.13,
    )
    for x, y in ((p.x0 + 0.68, p.y0 + 0.59), (p.x1 - 0.68, p.y1 - 0.59)):
        p.rect((x, y), (0.49, 0.52), TEAL, height=0.14, foot=0.47)
    for i, (x, y) in enumerate(spots(s, plane), 1):
        p.plate.disk(p.xy(x, y), 0.44 * p.scale, (134, 188, 198), z=0.50)
        key = f"{plane}{i}"
        p.witness(key, (x, y), x=key + "u", y=key + "v", color=IVORY, z=1.18)
    return p.plate


def stop(s: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "INSTALLED HOLDER / STROKE AXIS X", (-2, 8, 0, 6), theme="limestone"
    )
    p.rect((3, 3.08), (7.25, 2.07), STEEL, height=0.31)
    p.rail((0, 3.04), (6, 3.04), WOOD, width=0.28)
    x = s["entry"]
    for y in (2.52, 3.61):
        p.rect((x, y), (0.35, 0.34), TEAL, height=0.35, foot=0.57)
    p.witness("entry", (x, 3.04), x="entry", z=1.18)
    p.text((x, 4.68), "Open keyed face", size=0.28, z=1.06)
    x = s["stop"]
    p.rect((x, 3.04), (0.36, 1.37), RUST, height=0.36, foot=0.58)
    p.witness("stop", (x, 3.04), x="stop", z=1.18)
    p.text((x, 1.45), "Probe stop", size=0.30, z=1.06)
    return p.plate


def bores(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("PROBE BORES / YZ REGISTER", (-5, 5, 0, 8), theme="slate")
    p.rect((0, 4), (9.16, 7.18), STEEL, height=0.32)
    for c, display in zip("abcd", DISPLAY, strict=True):
        x, y = s[c + "u"], s[c + "v"]
        p.plate.disk(p.xy(x, y), 0.57 * p.scale, (33, 48, 52), z=0.62)
        p.witness(c, (x, y), x=c + "u", y=c + "v", z=1.18)
        p.text((x + 0.79, y + 0.57), display, size=0.31, z=1.06)
    return p.plate


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        *(film(s, plane) for plane in ("xy", "xz", "yz")),
        stop(s),
        bores(s),
        spare_plate(
            "REMOVED REAR INSPECTION CAP",
            "Solid cap and long bench probe",
            fixture="housing",
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
