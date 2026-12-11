"""Four load-bearing feet after two separate wing hinges fold."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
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
    arrow,
    grid,
    mark,
    offcut,
    rail,
    tag,
)

CASE_ID = "folding_support_footprint"
TITLE = "Folding support footprint"
QUERY = "actual_ground_contact_hull_after_two_wing_turns"
QUESTION = (
    "Fold both wings to the stops. Which pad centers lie strictly inside the polygon "
    "formed by the feet that touch the floor? Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Pad {k}" for k in "ABCD"}
NAMES = (
    "left",
    "right",
    "x0",
    "y0",
    "x1",
    "y1",
    "x2",
    "y2",
    "x3",
    "y3",
    "raise",
    "gx",
    "gy",
    *(k + a for k in "ABCD" for a in "xy"),
)
BASE = dict(
    zip(
        NAMES,
        (0, 6, 0, 1, 1, 0, 0, 5, 3, 6, 2, -2, 3, 1, 4, 3, 4, 6, 1, 3, 5),
        strict=True,
    )
)
TWIN = BASE | {"raise": 0}
CONTROLS = {
    "grip_on_floor": (TWIN, "ABD"),
    "sample_a_inboard": (BASE | {"Ax": 2, "Ay": 3}, "ABD"),
}


def answer(s: dict[str, int]) -> str:
    contacts = [
        (s["left"] + s["x0"], s["y0"]),
        (s["right"] - s["x1"], s["y1"]),
        (s["right"] - s["x2"], s["y2"]),
        (s["left"] + s["x3"], s["y3"]),
    ]
    if s["raise"] == 0:
        contacts.append((s["gx"], s["gy"]))

    def enclosed(x: int, y: int) -> bool:
        return all(
            (bx - ax) * (y - ay) - (by - ay) * (x - ax) > 0
            for (ax, ay), (bx, by) in zip(
                contacts, contacts[1:] + contacts[:1], strict=True
            )
        )

    return "".join(k for k in "ABCD" if enclosed(s[k + "x"], s[k + "y"]))


def pivots(s: dict[str, int]) -> Plate:
    plate = Plate("Hinges of the two independent folding wings", 17, 11)
    axes = grid(plate, "floor", (-4.47, -0.74), 10, 4, 0.87, back=ALLOY)
    for name, color in (("left", BLUE), ("right", RED)):
        x = axes[0].point(s[name])[0]
        plate.rect((x, 1.04), (0.37, 3.96), color, depth=0.43, z=0.24)
        for j in range(5):
            plate.rect((x, 0.15 + 0.56 * j), (0.60, 0.22), IRON, depth=0.36, z=0.42)
        arrow(
            plate,
            (x + (-1 if name == "left" else 1) * 1.28, 0.52),
            (x, 0.52),
            color,
            z=0.65,
        )
        rail(
            plate,
            name,
            -1.78 - 1.66 * (name == "right"),
            ((name, s[name], color),),
            label=name.upper() + " HINGE",
            start=-3.36,
            count=9,
        )
    return plate


def wings(s: dict[str, int]) -> Plate:
    plate = Plate("Opposite wing undersides with four corner shoe positions", 19, 11)
    for group, (cx, color, items) in enumerate(
        ((-7.20, BLUE, (0, 3)), (1.35, RED, (1, 2)))
    ):
        axes = grid(plate, f"wing{group}", (cx, -3.64), 5, 7, 0.95, back=color)
        plate.rect((cx, -0.34), (0.32, 6.56), IRON, depth=0.32, z=0.25)
        tag(
            plate,
            (cx + 2.47, 3.72),
            "LEFT WING" if group == 0 else "RIGHT WING",
            size=0.43,
        )
        arrow(plate, (cx + 4.5, -2.4), (cx + 4.5, 0.9), CREAM)
        for k in items:
            mx, my = s["x" + str(k)], s["y" + str(k)]
            p = (axes[0].point(mx)[0], axes[1].point(my)[1])
            plate.disk(p, 0.33, BLACK, z=0.33)
            mark(
                plate,
                f"foot{k}",
                axes,
                (mx, my),
                COLORS[k],
                keys=(f"x{k}", f"y{k}"),
                radius=0.16,
            )
    return plate


def pads(s: dict[str, int]) -> Plate:
    plate = Plate("Top of the central deck with four pad centers", 17, 11)
    axes = grid(plate, "deck", (-4.72, -3.48), 8, 7, 0.95, back=ALLOY, left=2)
    for j, k in enumerate("ABCD"):
        mx, my = s[k + "x"], s[k + "y"]
        x, y = axes[0].point(mx)[0], axes[1].point(my)[1]
        plate.rect((x, y), (0.68, 0.58), COLORS[j], depth=0.16, z=0.27)
        mark(plate, k, axes, (mx, my), COLORS[j], keys=(k + "x", k + "y"))
        tag(plate, (x + 0.52, y + 0.32), k, size=0.50, z=0.42)
    return plate


def floor_gap(s: dict[str, int]) -> Plate:
    plate = Plate("End elevation and shoulder grip height above the floor", 17, 11)
    yfloor = 1.15
    plate.strip((-7.10, yfloor), (4.82, yfloor), IRON, width=0.16, z=0.26)
    for px, color in ((1.1, BLUE), (3.78, RED)):
        plate.rect((px, 2.41), (0.48, 2.50), color, depth=0.36, z=0.25)
    handle_bottom = yfloor + 0.91 * s["raise"]
    plate.rect(
        (-4.36, 0.5 * (4.63 + handle_bottom)),
        (0.45, 4.63 - handle_bottom),
        BLACK,
        depth=0.23,
        z=0.34,
    )
    plate.rect((-2.80, 4.65), (4.62, 0.25), ALLOY, depth=0.28, z=0.35)
    arrow(plate, (-4.10, handle_bottom), (-2.41, handle_bottom), TEAL, z=0.56)
    for j, (field, name, left) in enumerate(
        (("raise", "FLOOR GAP", 0), ("gx", "GRIP X", 3), ("gy", "GRIP Y", 0))
    ):
        rail(
            plate,
            field,
            -0.50 - 1.62 * j,
            ((field, s[field], TEAL),),
            label=name,
            start=-2.95,
            count=7,
            left=left,
        )
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            pivots(worlds[v]),
            wings(worlds[v]),
            pads(worlds[v]),
            floor_gap(worlds[v]),
            offcut(
                "Detached trolley with casters and a short folded handle",
                "trolley",
                color=TEAL,
            ),
        ],
        answer,
    )
