"""Measured optical layout and exact case verdict."""

from fractions import Fraction as F
from typing import Any

from spatial_benchmark.dataset.authoring.optics_survey import (
    RUST,
    SHADOW,
    STEEL,
    WOOD,
    OpticalSurvey,
)
from spatial_benchmark.dataset.authoring.room_survey import STONE
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    Plate,
    layout,
)

CASE_ID = "oppositely_clipped_mask_shadows"
TITLE = "Oppositely Clipped Mask Shadows"
QUERY = CASE_ID
QUESTION = "For which test lamps is more than half the marked strip in shadow at the same positions in both separate mask tests? Select all that apply."
OPTIONS = {"A": "Lamp A", "B": "Lamp B", "C": "Lamp C", "D": "Lamp D"}

State = dict[str, int]
BASE = {
    "camA": -4,
    "camB": 1,
    "camC": 0,
    "camD": -5,
    "visA": -12,
    "visB": 9,
    "visC": -2,
    "visD": 9,
    "test0": -5,
    "test1": 6,
    "eyeA": -8,
    "eyeB": -7,
    "eyeC": 2,
    "eyeD": 9,
}
TWIN = BASE | {"visC": -8}
CONTROLS = {
    "without_1": (BASE | {"camB": 5}, "CD"),
    "without_2": (BASE | {"visC": -8}, "ABC"),
    "without_3": (BASE | {"test0": -1}, "ABC"),
    "without_4": (BASE | {"eyeA": -4}, "AC"),
    "paired": (BASE | {"visC": -8}, "ABC"),
}


def trace(s: State, c: str, omit: str = "") -> dict[str, Any]:
    """Reconstruct masks from opposite clipped silhouettes then compose both shadow tests."""
    # Calibration ray from each pinhole through the silhouette edges is
    # crossed at the mask plane, 1/3 of the source-to-diagnostic distance.
    al = F(2 * s["camA"] + s["visA"], 3)
    ah = F(2 * s["camB"] + s["visB"], 3)
    bl = F(s["camC"] + 2 * s["visC"], 3)
    bh = F(s["camD"] + 2 * s["visD"], 3)
    eye = s["eye" + c]
    a = (eye + 3 * (al - eye), eye + 3 * (ah - eye))
    b = (eye + F(3, 2) * (bl - eye), eye + F(3, 2) * (bh - eye))
    lo, hi = s["test0"], s["test1"]
    t = F(hi - lo, 2)
    overlap = max(F(0), min(F(hi), a[1], b[1]) - max(F(lo), a[0], b[0]))
    if omit == "near_only":
        overlap = max(F(0), min(F(hi), a[1]) - max(F(lo), a[0]))
    if omit == "far_only":
        overlap = max(F(0), min(F(hi), b[1]) - max(F(lo), b[0]))
    return {
        "recovered_masks": (al, ah, bl, bh),
        "shadows": (a, b),
        "overlap": overlap,
        "pass": overlap > t,
    }


def answer(s: State) -> str:
    return "".join(c for c in "ABCD" if trace(s, c)["pass"])


def stations(
    title: str,
    s: dict[str, int],
    prefix: str,
    bounds: tuple[int, int],
    *,
    square: bool = False,
) -> Plate:
    low, high = bounds
    p = OpticalSurvey(title, (-1, 12, low, high), theme="limestone")
    for i, c in enumerate("ABCD"):
        x = 1 + 3 * i
        y = s[prefix + c]
        p.rail((x, low + 0.29), (x, high - 0.29), STEEL, width=0.105)
        if square:
            p.rect((x, y), (0.64, 0.64), STONE, height=0.22)
        else:
            p.accent((x, y), STONE, radius=0.24)
        p.witness(prefix + c, (x, y), y=prefix + c, label=c)
    return p.plate


def spare() -> Plate:
    p = OpticalSurvey("RECEIVER FILM / PROTECTIVE BACK", (0, 10, 0, 6), theme="linen")
    p.rect((5.6, 3.2), (5.7, 2.3), SHADOW, height=0.17)
    p.rail((2.3, 2.2), (2.3, 4.3), RUST, width=0.22)
    p.rect((6.8, 4.3), (1.2, 0.76), WOOD, height=0.25)
    p.text((5, 0.65), "Separate backing board")
    return p.plate


def plates(s: State) -> list[Plate]:
    images = []
    for depth, suffixes, label in ((4, "AB", "NEAR MASK"), (8, "CD", "FAR MASK")):
        p = OpticalSurvey(
            f"{label} X={depth} / TWO EDGE EXPOSURES", (-2, 14, -15, 13), theme="slate"
        )
        for shot, (pair, sign) in enumerate(zip(suffixes, (-1, 1), strict=True), 1):
            sy, vy = s["cam" + pair], s["vis" + pair]
            p.accent((0, sy), CREAM, radius=0.24)
            p.witness(
                "cam" + pair,
                (0, sy),
                y="cam" + pair,
                label=f"Trial {shot} lamp",
                offset=(0.60, 0.12),
            )
            edge = max(-14, min(12, vy - sign * 4))
            p.rail((12, vy), (12, edge), SHADOW, width=0.61, flush=True)
            p.witness(
                "vis" + pair,
                (12, vy),
                y="vis" + pair,
                label=f"Trial {shot} edge",
                offset=(-2.25, 0.12),
            )
        p.text((6, -13), "SOURCE X=0 / RECEIVER X=12", size=0.28)
        images.append(p.plate)
    t = OpticalSurvey("MARKED RECEIVER STRIP AT X=12", (8, 16, -8, 10), theme="clay")
    t.rail((12, s["test0"]), (12, s["test1"]), STEEL, width=0.5, flush=True)
    t.witness("test0", (12, s["test0"]), y="test0")
    t.witness("test1", (12, s["test1"]), y="test1")
    eyes = stations("TEST LAMPS AT X=0", s, "eye", (-11, 12))
    return [*images, t.plate, eyes, spare()]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
