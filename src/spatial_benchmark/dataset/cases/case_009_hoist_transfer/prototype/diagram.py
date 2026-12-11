"""Private plan for survey circles, sweep, camera frames and tile registers."""

from math import atan2, cos, hypot, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_009_hoist_transfer.layout import (
    FEATURES,
    VIEWS,
)


def draw_plan(case: CaseDefinition, layout: Record, output: Path) -> None:
    canvas = Image.new("RGB", (1260, 850), "#f7f5ec")
    draw = ImageDraw.Draw(canvas)
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    body = ImageFont.truetype("DejaVuSans.ttf", 17)

    def pixel(
        p: list[int] | tuple[int, int] | tuple[float, float],
    ) -> tuple[float, float]:
        return 555 + p[0] * 0.043, 420 - p[1] * 0.043

    draw.text((34, 21), case.title, font=heading, fill="#243639")
    draw.text(
        (34, 61),
        "Private survey and transfer geometry · 0.5 m per floor tile",
        font=body,
        fill="#365257",
    )
    state = layout["states"]["base"]
    c, start, stop, p2 = (state[key] for key in ("pivot", "START", "STOP", "P2"))
    radius = hypot(p2[0] - c[0], p2[1] - c[1])
    first = atan2(start[1] - c[1], start[0] - c[0])
    last = atan2(stop[1] - c[1], stop[0] - c[0])
    turn = (last - first) % (2 * pi)
    angles = [first + i * turn / 96 for i in range(97)]
    arc = [pixel((c[0] + radius * cos(a), c[1] + radius * sin(a))) for a in angles]
    draw.polygon([pixel(c), *arc], fill="#d8e9dc")
    x0, y0, x1, y1 = layout["room_extent_in_tiles"]
    for x in range(x0, x1 + 1):
        draw.line(
            [pixel((x * 1000, y0 * 1000)), pixel((x * 1000, y1 * 1000))], fill="#dedad0"
        )
    for y in range(y0, y1 + 1):
        draw.line(
            [pixel((x0 * 1000, y * 1000)), pixel((x1 * 1000, y * 1000))], fill="#dedad0"
        )
    cx, cy = pixel(c)
    diameter = radius * 0.043
    draw.ellipse(
        (cx - diameter, cy - diameter, cx + diameter, cy + diameter),
        outline="#a69d92",
        width=2,
    )
    draw.line([pixel(c), *arc, pixel(c)], fill="#48775b", width=3)

    for view, color in ((1, "#328d88"), (4, "#77724a"), (5, "#994928"), (6, "#776991")):
        (left, bottom, right, top), *_ = VIEWS[view]
        draw.rectangle(
            (*pixel((left, top)), *pixel((right, bottom))), outline=color, width=2
        )
        px, py = pixel((left, top))
        draw.text(
            (px + 7, py + 6), "1–3" if view == 1 else str(view), font=body, fill=color
        )
    for label, mark in layout["ties"].items():
        x, y = pixel(mark)
        color = {"green": "#328d88", "amber": "#994928", "violet": "#776991"}[
            label.split("_")[0]
        ]
        draw.rectangle((x - 5, y - 4, x + 5, y + 4), fill=color)

    for name in ("pivot", *FEATURES):
        x, y = pixel(state[name])
        color = "#c5493f" if name.startswith("P") else "#253d3c"
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=color)
        draw.text((x + 8, y - 19), name, font=body, fill=color)

    draw.text(
        (34, 798),
        "Green fill shows hook reach. Camera frame outlines use the color of the matching floor registers.",
        font=body,
        fill="#365257",
    )
    output.mkdir(parents=True, exist_ok=True)
    canvas.save(output / "text-prototype.png")
