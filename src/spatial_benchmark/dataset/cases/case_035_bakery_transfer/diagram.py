"""Draw the private guide deck and projected receiver geometry."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.diagram import INK
from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.layout import (
    ENTRY_Y,
    FILM,
    GATE_RADIUS,
    HIGH_HOOD_Y,
    LOW_HOOD_Y,
    OPTIONS,
)

SWATCHES = {"A": "#738cc6", "B": "#81b66f", "C": "#d9a463", "D": "#c37d73"}


def draw_deck(case: CaseDefinition, layout: Record, output: Path) -> None:
    canvas = Image.new("RGB", (1080, 820), "#faf9f5")
    draw = ImageDraw.Draw(canvas)
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 29)
    body = ImageFont.truetype("DejaVuSans.ttf", 18)

    def p(x: float, y: float) -> tuple[float, float]:
        return 60 + x * 0.142, 780 - y * 0.142

    def box(left: int, right: int, near: int, far: int, fill: str) -> None:
        draw.rectangle((*p(left, far), *p(right, near)), fill=fill, outline=INK)

    draw.text((45, 23), case.title, fill=INK, font=heading)
    draw.text(
        (45, 64), "Private plan · gate and lower receiver levels", fill=INK, font=body
    )
    box(170, 3460, 30, 4690, "#e3e7e5")
    box(170, 290, 60, 4690, "#68ad77")
    box(290, 3310, LOW_HOOD_Y, HIGH_HOOD_Y, "#ccd3d5")

    world = layout["worlds"]["base"]
    for mouth in world["mouths"]:
        label = mouth["label"]
        box(mouth["left"], mouth["right"], mouth["near"], mouth["far"], SWATCHES[label])
    for i, (entry, (x, y)) in enumerate(
        zip(layout["entry_x_mm"], world["discharge"], strict=True)
    ):
        marker = "#b8850b" if i == world["marked_intake"] else "#40585f"
        draw.line((p(entry, ENTRY_Y), p(x, HIGH_HOOD_Y), p(x, y)), fill=marker, width=4)
        cx, cy = p(x, y)
        radius = GATE_RADIUS * 0.142
        draw.ellipse(
            (cx - radius, cy - radius, cx + radius, cy + radius), outline=INK, width=2
        )
    for x, y in layout["bolt_centers_mm"]:
        u, v = p(x, y)
        draw.ellipse((u - 5, v - 5, u + 5, v + 5), fill="#a86d3b")

    draw.text((616, 119), "Top-down capture charts", fill=INK, font=heading)
    for role, explanation in enumerate(
        ("Loader intake", "Closed gate plate", "Exposed receiver"), 1
    ):
        eye, width, roll = FILM[role]
        caption = (
            f"{role}. {explanation}\n    Chart width {width:.2f} m, roll {roll:+d}°"
        )
        draw.multiline_text(
            (616, 174 + 62 * (role - 1)), caption, fill=INK, font=body, spacing=5
        )
        u, v = p(eye[0] * 1000, eye[1] * 1000)
        x = u + 17 * (role - 2) if role > 1 else u
        draw.ellipse((x - 9, v - 9, x + 9, v + 9), fill="#305a68")
        draw.text((x, v), str(role), anchor="mm", fill="white", font=body)

    for i, (label, option) in enumerate(OPTIONS.items()):
        y = 392 + 37 * i
        draw.rectangle((618, y + 4, 641, y + 23), fill=SWATCHES[label], outline=INK)
        draw.text((655, y), option, fill=INK, font=body)

    output.mkdir(parents=True, exist_ok=True)
    canvas.save(output / "text-prototype.png")
