"""One finite mirror, two finite masks, and four closed walks on a fixed rail."""

from fractions import Fraction
from itertools import product

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "reflection_return_shield"
CORE = (2, 3, 4, 5)
RELEASE = (1, *CORE)
ROLES = {
    1: "Spare red-tag assembly on the service shelf",
    2: "Four walk intervals and the fixed eye rail",
    3: "Registered green tag and the finite silver face",
    4: "Foreground sleeve and its two faces",
    5: "Fitted shield and the unused matching seat",
    6: "Private camera at the start of C",
    7: "Private camera at the interior C witness",
    8: "Private camera at the end of C",
}
WITNESSES = (3900, 6120, 8500)
EYE_HEIGHT = 1.35
OPTIONS = {c: f"Walk {c}" for c in "ABCD"}
UNIT = 1000


def geometry() -> Record:
    base = {
        "rail_x": 0,
        "mirror_x": 8000,
        "mirror_y": [-2000, 2000],
        "tag": [5000, -1000],
        "sleeve": [3980, 4020, 0, 1500],
        "shield": [6980, 7020, 80, 510],
        "walks": [[-3500, -1000], [-2000, 1500], [3900, 8500], [8500, 12000]],
    }
    return {
        "core": list(CORE),
        "controls": {},
        "worlds": {
            "base": base,
            "twin": base | {"shield": [6980, 7020, 3150, 3580]},
        },
    }


def range_at(
    rail: Fraction,
    mirror: Fraction,
    tx: Fraction,
    ty: Fraction,
    eye: Fraction,
    face: Fraction,
    outgoing: bool,
) -> Fraction:
    depth = 2 * mirror - tx - rail
    if outgoing:
        return ty + (face - tx) * (eye - ty) / depth
    return eye + (face - rail) * (ty - eye) / depth


def clearances(
    w: Record, walks: list[int], *, include_return: bool = True
) -> tuple[Fraction, ...]:
    rail = Fraction(w["rail_x"])
    mirror = Fraction(w["mirror_x"])
    tx, ty = map(Fraction, w["tag"])

    def samples(depths: list[int], outgoing: bool) -> list[Fraction]:
        return [
            range_at(rail, mirror, tx, ty, Fraction(y), Fraction(x), outgoing)
            for y, x in product(walks, depths)
        ]

    bounce = samples([w["mirror_x"]], False)
    pane_lo, pane_hi = w["mirror_y"]
    in_mirror = min(min(bounce) - pane_lo, pane_hi - max(bounce))
    result = [in_mirror]
    for lens, outgoing in (("sleeve", False), ("shield", False), ("shield", True)):
        if outgoing and not include_return:
            continue
        front, back, lo, hi = w[lens]
        crossed = samples([front, back], outgoing)
        result.append(max(lo - max(crossed), min(crossed) - hi))
    return tuple(result)


def answer(w: Record) -> str:
    return "".join(
        c
        for c, walk in zip("ABCD", w["walks"], strict=True)
        if min(clearances(w, walk)) > 0
    )


def view(role: int) -> View:
    return View(role, ROLES[role], (0, 0, 1), (1, 0, 1), 30, f"v{role}")
