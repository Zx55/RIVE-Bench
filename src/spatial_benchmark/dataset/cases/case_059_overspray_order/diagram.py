"""Draw the old two-cover overlap and the unmarked print for review."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import COLORS

TINTS = {
    "green": (76, 126, 77, 157),
    "amber": (178, 128, 39, 157),
    "rust": (163, 88, 52, 130),
}


def draw(_case: CaseDefinition, layout: Record, root: Path) -> None:
    node = layout["worlds"]["base"]
    support = Image.new("RGB", (1370, 960), "#e9e2cc")
    huge = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    label = ImageFont.truetype("DejaVuSans.ttf", 20)
    dark = "#2c4036"
    ink = ImageDraw.Draw(support)
    ink.text(
        (43, 29),
        "Overspray order · reconstructed upper footprints",
        fill=dark,
        font=huge,
    )
    ink.text(
        (46, 87),
        "The two dark outlines are the cleaned green and amber plates. Rust sat below the print.",
        fill=dark,
        font=label,
    )
    scale, x0, y0 = 56, 222, 851
    for i in range(17):
        x = x0 + i * scale
        ink.line(
            (x, y0, x, y0 - 12 * scale), fill="#c9bda4", width=2 if i % 4 == 0 else 1
        )
    for j in range(13):
        y = y0 - j * scale
        ink.line(
            (x0, y, x0 + 16 * scale, y), fill="#c9bda4", width=2 if j % 4 == 0 else 1
        )
    frame = support.convert("RGBA")
    for name in COLORS:
        if not node["cover_order_above_print"][name]:
            continue
        layer = Image.new("RGBA", frame.size)
        draw = ImageDraw.Draw(layer)
        a, b, c, d = node["cover_footprints"][name]
        draw.rectangle(
            (x0 + a * scale, y0 - d * scale, x0 + c * scale, y0 - b * scale),
            fill=TINTS[name],
            outline=dark,
            width=3,
        )
        frame = Image.alpha_composite(frame, layer)
    draw = ImageDraw.Draw(frame)
    for letter, (x, y, r) in node["medallions"].items():
        a, b = (x0 + x * scale, y0 - y * scale)
        t = r * scale
        draw.ellipse((a - t, b - t, a + t, b + t), outline=dark, width=5)
        draw.text((a, b), letter, font=huge, fill=dark, anchor="mm")
    root.mkdir(parents=True, exist_ok=True)
    frame.convert("RGB").save(root / "world-review.png")
