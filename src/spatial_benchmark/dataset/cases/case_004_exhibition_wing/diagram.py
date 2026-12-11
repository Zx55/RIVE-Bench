"""Generate a private plan from the same layout used for the native captures."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.layout import (
    BASE,
    CAMERAS,
    MOSAIC,
    ROW_Y,
    SCREEN,
    chart,
    connector_centers,
    geometry,
)


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    if layout != geometry():
        raise ValueError("The private plan requires the same world as the render pool.")
    image = Image.new("RGB", (1335, 1190), "#f6f0e5")
    draw = ImageDraw.Draw(image)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 31)
    body = ImageFont.truetype("DejaVuSans.ttf", 20)
    detail = ImageFont.truetype("DejaVuSans.ttf", 16)
    ink = "#292f2b"
    draw.text((37, 28), case.title, fill=ink, font=title)
    draw.text(
        (39, 76),
        "Private construction plan on the 400 mm floor grid",
        fill=ink,
        font=body,
    )

    def px(x: float, y: float) -> tuple[float, float]:
        return 369 + 22 * x, 760 - 22 * y

    for x in range(-12, 14):
        draw.line((px(x, -16), px(x, 28)), fill="#e5dfd4")
    for y in range(-16, 29):
        draw.line((px(-12, y), px(13, y)), fill="#e5dfd4")
    for role in range(3, 8):
        (x, X), (y, Y) = chart(BASE, role).bounds()
        draw.rectangle((px(x, Y), px(X, y)), outline="#92857b", width=2)
        i, j = px(x, Y)
        draw.text((i + 6, j + 5), str(role), fill="#92857b", font=detail)
    draw.line([px(x, y) for x, y in connector_centers(BASE)], fill="#697e69", width=4)
    draw.line((px(0, -16), px(0, 0)), fill=MOSAIC["origin"], width=3)
    bx, by = BASE.positions()["blue"]
    draw.line((px(bx, by), px(bx, by + ROW_Y + 0.64)), fill=MOSAIC["blue"], width=3)
    (left, right), (front, back), _vertical = SCREEN
    draw.rectangle(
        (px(bx + left, by + back), px(bx + right, by + front)), fill="#775c41"
    )
    lamp = bx + float(BASE.lamp_x), by + ROW_Y
    for camera in CAMERAS:
        x, y, _ = camera.eye
        draw.line((px(bx + x, by + y), px(*lamp)), fill="#a9745e", width=2)
    for name, (x, y) in BASE.positions().items():
        u, v = px(x, y)
        draw.ellipse((u - 6, v - 6, u + 6, v + 6), fill=MOSAIC[name])
        draw.text((u + 9, v + 1), name, fill=ink, font=detail)
    beige_x, beige_y = BASE.positions()["amber"]
    u, v = px(beige_x - 3, beige_y)
    draw.ellipse((u - 6, v - 6, u + 6, v + 6), outline=MOSAIC["amber"], width=3)
    draw.text((u - 30, v - 26), "alternate", fill=ink, font=detail)
    u, v = px(*lamp)
    draw.ellipse((u - 7, v - 7, u + 7, v + 7), fill="#c94940")
    draw.text((u + 14, v - 13), "globe", font=detail, fill=ink)
    for m in BASE.mats:
        x = float(m.x)
        y = float(m.y) + (-4 if m.name in "AB" else -10)
        u, v = px(x, y)
        draw.text((u, v), m.name, fill="#795371", font=detail, anchor="mm")
        tip = v - m.heading_y * 22
        draw.line((u, v - m.heading_y * 10, u, tip), fill="#795371", width=2)
        draw.polygon(
            ((u, tip), (u - 4, tip + m.heading_y * 5), (u + 4, tip + m.heading_y * 5)),
            fill="#795371",
        )

    notes = (
        "1–2   Opposing level views expose opposite shelf shoulders.",
        "3      Charcoal floor seam to green through the front connector.",
        "4      Green to one of two ochre rings, from a rotated survey.",
        "5      Match the ivory corner, then reach the blue shelf datum.",
        "6–7   Each pair faces its own arrows beside the foyer seam.",
    )
    draw.text((690, 242), "Original view roles", font=title, fill=ink)
    for i, note in enumerate(notes):
        draw.text((690, 316 + i * 48), note, font=body, fill=ink)
    draw.text((690, 646), "Private checks", font=title, fill=ink)
    for i, note in enumerate(
        (
            "Three short connectors can shift independently.",
            "The signed shifts are +4, −10 and +2 tiles.",
            "The placement interval is carried back to the mat frames.",
            "Only strictly positive signed intervals select a mat.",
        )
    ):
        draw.text((690, 721 + i * 48), note, font=body, fill=ink)
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "text-prototype.png")
