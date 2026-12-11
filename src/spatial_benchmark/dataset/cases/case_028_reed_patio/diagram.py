"""Draw the private patio geometry, leaving the solver views unmarked."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_028_reed_patio.layout import (
    FILMS,
    OPTIONS,
    PAD_ROW,
    ROW,
    SCREEN,
    STATES,
    geometry,
)


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    if layout != geometry():
        raise ValueError(
            "Private patio plan requires the same layout as the camera pool."
        )
    image = Image.new("RGB", (1180, 815), "#f6f4ee")
    draw = ImageDraw.Draw(image)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 32)
    font = ImageFont.truetype("DejaVuSans.ttf", 20)
    ink = "#2d423f"
    draw.text((32, 27), case.title, fill=ink, font=title)
    draw.text((32, 68), "Private support interval and camera plan", fill=ink, font=font)

    def xy(x: float, y: float) -> tuple[float, float]:
        return 272 + 70 * x, 443 - 70 * y

    for x in range(-3, 12):
        draw.line([xy(x, -4.45), xy(x, 4.6)], fill="#dcd9cb")
    for y in range(-4, 5):
        draw.line([xy(-3, y), xy(11, y)], fill="#dcd9cb")
    draw.line([xy(0, -4.45), xy(0, 4.55)], fill="#558481", width=4)
    draw.line([xy(8, -4.45), xy(8, 4.55)], fill="#ab7651", width=4)
    draw.line([xy(0, ROW), xy(8, ROW)], fill="#538680", width=4)
    for index, film in enumerate(FILMS):
        color = ("#356283", "#783359")[index]
        cx, cy, _ = film.eye
        rays = [
            cx + (x - cx) * (ROW - cy) / (y - cy) for x in SCREEN[0] for y in SCREEN[1]
        ]
        boundary = min(rays) if index == 0 else max(rays)
        draw.line([xy(cx, cy), xy(boundary, ROW)], fill=color, width=4)
        px, py = xy(cx, cy)
        draw.ellipse((px - 7, py - 7, px + 7, py + 7), fill=color)
        draw.text((px - 38, py + 11), f"Camera {index + 1}", fill=color, font=font)
    (a, b), (c, d), _ = SCREEN
    draw.rectangle((xy(a, d), xy(b, c)), fill="#825a3c")
    draw.text(xy(a + 0.32, c - 0.19), "Raised reed panel", fill=ink, font=font)
    x, y = xy(STATES["base"].pot_x / 1000, ROW)
    draw.ellipse((x - 9, y - 9, x + 9, y + 9), fill="#ce8638")
    draw.text((x + 12, y - 37), "Hidden pot", font=font, fill=ink)
    for letter, pad in zip(OPTIONS, STATES["base"].pads, strict=True):
        x = pad / 1000
        draw.rounded_rectangle(
            (xy(x - 0.275, PAD_ROW + 0.275), xy(x + 0.275, PAD_ROW - 0.275)),
            radius=4,
            fill="#39545a",
        )
        draw.text(xy(x, PAD_ROW), letter, fill="white", font=font, anchor="mm")
    draw.text(
        (32, 764),
        "The separately cropped pavers use the same longitudinal strips as the rear support row.",
        fill=ink,
        font=font,
    )
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "text-prototype.png")
