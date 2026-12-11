"""A fixed line length, physical guide obstacles, and hidden vertical runs."""

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    STONE,
    TIMBER,
    BASE,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("length", *(f"{a}{k}" for a in "ABCD" for k in ("run", "rise", "clear")))
BASE_WORLD = dict(zip(FIELDS, (13, 9, 1, 1, 11, 5, 1, 8, 1, 0, 8, 2, 1), strict=True))
TWIN_WORLD = {**BASE_WORLD, "Cclear": 1}
CONTROLS = {
    "clear_middle_guide": (TWIN_WORLD, "ACD"),
    "longer_line": ({**BASE_WORLD, "length": 18}, "ABD"),
    "lower_guide": ({**BASE_WORLD, "Brise": 1}, "ABD"),
}


def answer(w: dict[str, int]) -> str:
    return "".join(
        a
        for a in "ABCD"
        if w[f"{a}clear"] and w[f"{a}run"] + w[f"{a}rise"] <= w["length"]
    )


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((1.0, 0.0), (20.0, 15.0), -0.08, (144, 146, 124))
    line_y = -6.25
    for i in range(w["length"]):
        s.box(
            (-6.2 + i * 0.8, line_y, 0.12),
            (0.72, 0.34, 0.12),
            TIMBER,
            "Line issue tray frame",
        )
    s.beam(
        (-6.60, line_y, 0.24),
        (-6.60 + 0.8 * w["length"], line_y, 0.24),
        0.074,
        (208, 168, 74),
        "Issued line",
    )
    for k, x in enumerate((-6.60, -6.60 + 0.8 * w["length"])):
        s.cylinder((x, line_y, 0.21), 0.19, 0.24, BASE, "Round line end collar")
        s.mark(f"budget{k}", (x, line_y, 0.35), PALETTE[6], 0.105)
    for i, a in enumerate("ABCD"):
        y = -3.55 + 2.55 * i
        run = w[f"{a}run"]
        rise = w[f"{a}rise"]
        left = -6.0
        right = left + 0.80 * run
        z = 0.35 + 0.80 * rise
        bend = left + 1.2 + i * 1.4
        s.floor(
            ((left + right) / 2, y),
            (right - left + 1.1, 1.34),
            -0.037 + i * 0.004,
            STONE,
        )
        s.beam((left, y, 0.35), (bend, y, 0.35), 0.13, TIMBER, "Low rope guide")
        s.beam((bend, y, 0.35), (bend, y, z), 0.13, TIMBER, "Upward guide")
        s.beam((bend, y, z), (right, y, z), 0.13, TIMBER, "Raised rope guide")
        for u in range(run + 1):
            x = left + u * 0.8
            guide_height = 0.35 if x < bend else z
            s.box(
                (x, y, guide_height - 0.17),
                (0.09, 0.32, 0.22),
                BASE,
                "Guide clamp pitch",
            )
        for u in range(rise + 1):
            s.box(
                (bend, y, 0.35 + u * 0.8),
                (0.27, 0.17, 0.10),
                BASE,
                "Vertical guide clamp",
            )
        for x in (left, right):
            s.beam((x, y, 0.0), (x, y, z - 0.02), 0.10, BASE, "Hook support")
        s.cylinder((left, y, 0.32), 0.15, 0.07, PALETTE[6], "White eyelet")
        s.box((right, y, z), (0.31, 0.45, 0.22), PALETTE[i], "Hook plate")
        s.label(a, (right + 0.10, y + 0.36, z + 0.02), 0.36, color=PALETTE[i])
        for j, x in enumerate((left, right)):
            s.mark(
                f"{a}plan{j}", (x, y + 0.24, z + 0.18 if j else 0.41), PALETTE[i], 0.105
            )
        for flag, xx, zz in (("low", bend - 0.27, 0.35), ("high", bend + 0.27, z)):
            s.beam((xx, y, zz), (xx, y - 0.79, zz), 0.055, BASE, "Grade sighting arm")
            s.beam(
                (xx, y - 0.79, zz),
                (xx, y - 0.79, zz + 1.29),
                0.052,
                TIMBER,
                "Equal-height guide reference",
            )
            s.mark(
                f"{a}{flag}", (xx, y - 0.84, zz + 1.29), PALETTE[i], 0.115, face="front"
            )
        rack = (right + 0.72, y + 0.75) if w[f"{a}clear"] else (bend + 0.48, y)
        s.box((rack[0], rack[1], 0.75), (0.50, 0.68, 1.50), BASE, "Fixed tall frame")
        s.mark(f"{a}frame", (rack[0], rack[1], 1.54), PALETTE[5], 0.13)
        s.clutter((left + 0.6, y - 0.73, 0.33), size=(0.74, 0.61, 0.63))
    s.floor((6.90, 4.9), (6.1, 2.12), 0.0, TIMBER)
    s.beam((4.5, 4.9, 0.28), (9.2, 4.9, 0.28), 0.12, (208, 168, 74), "Spare hose")
    for x in (4.5, 9.2):
        s.box((x, 4.9, 0.28), (0.33, 0.31, 0.28), BASE, "Square spare coupler")
    s.shot((-0.8, -6.25, 19.0), (-0.8, -6.25, 0.2), 12.4, "budget0", "budget1")
    s.shot(
        (-1.0, 0.0, 27.0),
        (-1.0, 0.0, 0.0),
        17.5,
        *(f"{a}{k}" for a in "ABCD" for k in ("plan0", "plan1", "frame")),
    )
    s.shot(
        (21.0, -35.0, 3.65),
        (-0.5, 0.0, 3.65),
        19.5,
        *(f"{a}{k}" for a in "ABCD" for k in ("low", "high")),
    )
    s.shot((6.9, 2.85, 7.0), (6.9, 4.9, 0.25), 6.2)
    return s


def decode(e: Record) -> dict[str, int]:
    values = {
        "length": round(
            abs(point(e["1"], "budget1")[0] - point(e["1"], "budget0")[0])
            * 12.4
            / (1120 * 0.8)
        )
    }
    for a in "ABCD":
        head, tail = (point(e["2"], f"{a}plan{i}") for i in (0, 1))
        frame = point(e["2"], f"{a}frame")
        values[f"{a}run"] = round(abs(tail[0] - head[0]) * 17.5 / (1120 * 0.8))
        values[f"{a}rise"] = round(
            abs(point(e["3"], f"{a}low")[1] - point(e["3"], f"{a}high")[1])
            * 19.5
            / (1120 * 0.8)
        )
        values[f"{a}clear"] = int(abs(frame[1] - tail[1]) > 30)
    return values


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
