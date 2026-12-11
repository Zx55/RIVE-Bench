"""A loose two-hook bridge above an indexed draw rack."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    BLACK,
    BLUE,
    IRON,
    WOOD,
    arrow,
    grid,
    mark,
    offcut,
    rail,
    tag,
)

CASE_ID = "reversible_clamp_bridge"
TITLE = "Reversible clamp bridge"
QUERY = "keyed_bridge_turnover_contact_with_hook_reach"
QUESTION = (
    "Turn the bridge over about its long edge and slide it to the striped stop. "
    "Which hook pairs can then engage it? Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Hook pair {letter}" for letter in "ABCD"}
NAMES = (
    "bx",
    "by",
    "cx",
    "cy",
    "offset",
    "slide",
    "gap",
    *(
        f"{letter}{role}"
        for letter in "ABCD"
        for role in ("bx", "by", "cx", "cy", "bd", "cd")
    ),
)
BASE = dict(
    zip(
        NAMES,
        (
            2,
            1,
            5,
            4,
            7,
            2,
            2,
            5,
            3,
            2,
            6,
            3,
            3,
            6,
            3,
            3,
            6,
            3,
            3,
            2,
            6,
            5,
            3,
            3,
            3,
            5,
            3,
            2,
            6,
            1,
            3,
        ),
        strict=True,
    )
)
TWIN = BASE | {"offset": 8}
CONTROLS = {
    "move_stop_across": (TWIN, "B"),
    "lengthen_brass_d": (BASE | {"Dbd": 3}, "AD"),
}


def answer(s: dict[str, int]) -> str:
    b = (s["offset"] - s["bx"], s["slide"] + s["by"])
    c = (s["offset"] - s["cx"], s["slide"] + s["cy"])
    return "".join(
        k
        for k in "ABCD"
        if b == (s[k + "bx"], s[k + "by"])
        and c == (s[k + "cx"], s[k + "cy"])
        and min(s[k + "bd"], s[k + "cd"]) > s["gap"]
    )


def bridge(s: dict[str, int]) -> Plate:
    plate = Plate("Open clamp bridge, viewed through its keyed face", 16, 10)
    axes = grid(plate, "bridge", (-3.22, -2.72), 7, 6, 0.91, back=IRON)
    plate.strip((-3.22, -2.75), (-3.22, 2.88), BLACK, width=0.27, z=0.26)
    plate.rect((-4.34, -2.6), (0.50, 0.48), BRASS, depth=0.23, z=0.29)
    for color, name in ((BRASS, "b"), (BLUE, "c")):
        x, y = s[name + "x"], s[name + "y"]
        p = (axes[0].point(x)[0], axes[1].point(y)[1])
        plate.rect(p, (0.58, 0.44), BLACK, depth=0.11, z=0.28)
        mark(
            plate, name, axes, (x, y), color, keys=(name + "x", name + "y"), radius=0.16
        )
    tag(plate, (-0.08, 3.77), "UNDERSIDE / LONG HINGE", size=0.49)
    return plate


def stop(s: dict[str, int]) -> Plate:
    plate = Plate("Slotted rack with two positive indexed stop offsets", 16, 10)
    axes = grid(plate, "bed", (-5.3, -0.01), 9, 4, 0.82, back=WOOD)
    plate.strip((-5.3, -0.08), (-5.3, 3.30), IRON, width=0.29, z=0.28)
    ox = axes[0].point(s["offset"])[0]
    plate.rect((ox, 1.61), (0.34, 3.3), IRON, depth=0.2, z=0.28)
    for i in range(5):
        plate.strip(
            (ox - 0.15, 0.35 + 0.62 * i),
            (ox + 0.15, 0.55 + 0.62 * i),
            CREAM,
            width=0.04,
            z=0.396,
        )
    arrow(plate, (0.14, 1.92), (ox + 1.24, 1.92), BLUE)
    plate.rect((ox + 0.42, 1.34), (0.48, 0.33), BRASS, depth=0.17, z=0.35)
    for y, field, desc in (
        (-1.85, "offset", "STRIPED STOP ACROSS"),
        (-3.45, "slide", "END STOP ALONG"),
    ):
        rail(
            plate,
            field,
            y,
            ((field, s[field], BLUE),),
            label=desc,
            start=-2.31,
            count=9,
        )
    return plate


def rack(s: dict[str, int]) -> Plate:
    plate = Plate("Separate opposing hook pair beds A through D", 18, 12)
    for i, letter in enumerate("ABCD"):
        x, y = -7.21 + (i % 2) * 9.1, -4.96 + (1 - i // 2) * 5.55
        axes = grid(plate, letter, (x, y), 7, 6, 0.66, back=IRON)
        for color, kind in ((BRASS, "b"), (BLUE, "c")):
            mx, my = s[letter + kind + "x"], s[letter + kind + "y"]
            point = (axes[0].point(mx)[0], axes[1].point(my)[1])
            plate.rect(
                (point[0] + 0.23, point[1]), (0.78, 0.27), color, depth=0.32, z=0.25
            )
            mark(
                plate,
                letter + kind,
                axes,
                (mx, my),
                color,
                keys=(letter + kind + "x", letter + kind + "y"),
            )
        tag(plate, (x + 5.62, y + 2.15), letter, size=0.56)
    return plate


def depth(s: dict[str, int]) -> Plate:
    plate = Plate("Hook tip profiles next to the raised bridge gap", 17, 11)
    rail(
        plate,
        "gap",
        4.15,
        (("gap", s["gap"], BLACK),),
        label="BRIDGE GAP",
        start=-2.1,
        count=6,
    )
    for j, letter in enumerate("ABCD"):
        y = 2.2 - 1.83 * j
        for kind, color, offset in (("b", BRASS, -0.17), ("c", BLUE, 0.17)):
            val = s[letter + kind + "d"]
            plate.strip(
                (-3.64, y + offset),
                (-2.1 + 0.86 * val, y + offset),
                color,
                width=0.20,
                z=0.245,
            )
        rail(
            plate,
            letter,
            y - 0.37,
            (
                (letter + "bd", s[letter + "bd"], BRASS),
                (letter + "cd", s[letter + "cd"], BLUE),
            ),
            label=letter,
            start=-2.1,
            count=6,
        )
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            bridge(worlds[v]),
            stop(worlds[v]),
            rack(worlds[v]),
            depth(worlds[v]),
            offcut("Unkeyed clamp carrier with a drilled round bore", "hook_pair"),
        ],
        answer,
    )
