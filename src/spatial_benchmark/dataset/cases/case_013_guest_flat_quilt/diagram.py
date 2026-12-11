"""Draw an author-facing dependency and geometry board for the quilt prototype."""

from PIL import Image, ImageDraw, ImageFont

from pathlib import Path

from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.layout import (
    BASE,
    SLAT_SPANS,
)

BG = "#f7f3ea"
INK = "#223842"
MUTED = "#52656a"
BLUE = "#357585"
RED = "#bc413c"
WOOD = "#b98d5a"
GREEN = "#647e69"
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(
        FONT_DIR + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size
    )


def draw_plan(output: Path) -> None:
    image = Image.new("RGB", (1520, 910), BG)
    art = ImageDraw.Draw(image)
    art.text((50, 42), "041   The guest flat quilt", font=font(44, True), fill=INK)
    art.text(
        (52, 106),
        "Authoring view   •   7 source observations   •   6 distinct indoor zones",
        font=font(21),
        fill=MUTED,
    )
    titles = [
        ("Guest bedroom", "1  Read stitched patch"),
        ("Craft room", "2  Match pull and hinges • fold across"),
        ("Laundry alcove", "3  Match rotated board • fold along"),
        ("Connecting hall", "4  Follow the loaded lid to its runner"),
        ("Two linen bays", "5  Identify the docked lid heading"),
        ("Same two bays", "6–7  Separate slat layers"),
    ]
    rows = ((45, 173), (545, 173), (1044, 173), (45, 290), (545, 290), (1044, 290))
    for (x, y), (room, role) in zip(rows, titles, strict=True):
        art.rounded_rectangle(
            (x, y, x + 430, y + 80), 15, fill="#e7e5da", outline="#c7c8c0"
        )
        art.text((x + 15, y + 10), room, font=font(23, True), fill=INK)
        art.text((x + 15, y + 42), role, font=font(17), fill=MUTED)
        if x in (45, 545):
            art.text((x + 449, y + 20), "→", font=font(30, True), fill=BLUE)
    art.text((1231, 255), "↙", font=font(28, True), fill=BLUE)

    specs = (
        (220, "Flat quilt", BASE.patch, 1200),
        (595, "Folded in tray", BASE.tray_point(), 600),
        (970, "Upper slats", BASE.chest_point(), 600),
        (1320, "Lower slats", BASE.chest_point(), 600),
    )
    for cx, label, (px, py), half in specs:
        cy, size = 633, 132
        scale = size / half
        art.text((cx, 441), label, anchor="mt", font=font(24, True), fill=INK)
        edges = (cx - size, cy - size, cx + size, cy + size)
        art.rectangle(edges, fill="#dbe3df", outline=INK, width=4)
        art.line((cx, cy - size, cx, cy + size), fill="#98aca9", width=2)
        art.line((cx - size, cy, cx + size, cy), fill="#98aca9", width=2)
        if label in ("Upper slats", "Lower slats"):
            upper = label == "Upper slats"
            spans = BASE.upper_spans if upper else SLAT_SPANS
            for span, text in zip(spans, "AB" if upper else "CD", strict=True):
                lo, hi = (bound * scale for bound in span)
                cross = 535 * scale
                box = (
                    (cx + lo, cy - cross, cx + hi, cy + cross)
                    if upper
                    else (cx - cross, cy - hi, cx + cross, cy - lo)
                )
                art.rectangle(box, fill=WOOD if upper else GREEN)
                at = (
                    (cx + (lo + hi) / 2, cy + 56)
                    if upper
                    else (cx - 56, cy - (lo + hi) / 2)
                )
                art.text(at, text, anchor="mm", font=font(25, True), fill=INK)
        x, y = cx + px * scale, cy - py * scale
        art.ellipse(
            (x - 10, y - 10, x + 10, y + 10), fill=RED, outline="white", width=3
        )
        art.text((cx, 800), f"({px}, {py}) mm", anchor="mt", font=font(19), fill=MUTED)
    art.text(
        (50, 863),
        "Geometry diagrams and positions are withheld from the solver.",
        font=font(20),
        fill=MUTED,
    )
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "text-prototype.png")
