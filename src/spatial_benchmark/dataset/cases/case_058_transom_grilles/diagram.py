"""Draw the loose and fitted aperture circuits for the text stage."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .geometry import reading, seated, survey_rear
from .layout import BAYS


def draw_plan(output: Path) -> None:
    image = Image.new("RGB", (1550, 660), "#f1ece2")
    d = ImageDraw.Draw(image)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 36)
    medium = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)
    body = ImageFont.truetype("DejaVuSans.ttf", 19)
    d.text(
        (52, 38),
        "Greenhouse transom · exact pattern development",
        font=title,
        fill="#274036",
    )
    outer, inner, reversed_, rings = seated("base")
    common = {k: outer[k] & inner[k] for k in BAYS}
    result = reading("base")["patches"]
    zones = [
        ("Copper front screen", outer, False),
        ("Green screen from its loose side", survey_rear(inner), False),
        ("Registered common apertures", common, True),
    ]
    for n, (caption, data, certificate) in enumerate(zones):
        px = 52 + 500 * n
        oy = 163
        width = 40
        d.text((px, 115), caption, font=medium, fill="#274036")

        def xy(x: float, y: float) -> tuple[float, float]:
            return (px + x * width, oy + y * width)

        d.rectangle([xy(-0.18, -0.18), xy(11.18, 11.18)], fill="#58746a")
        for k, (a, b) in BAYS.items():
            for x, y in data[k]:
                u, v = a + x + 0.5, b + y + 0.5
                d.rectangle(
                    [xy(u - 0.375, v - 0.375), xy(u + 0.375, v + 0.375)], fill="#f5ebce"
                )
                if (x + 1, y) in data[k]:
                    d.rectangle([xy(u, v - 0.29), xy(u + 1, v + 0.29)], fill="#f5ebce")
                if (x, y + 1) in data[k]:
                    d.rectangle([xy(u - 0.29, v), xy(u + 0.29, v + 1)], fill="#f5ebce")
            d.text(xy(a + 2.5, b + 5.52), k, font=body, fill="#fff8d8", anchor="mm")
            if certificate:
                if result[k]["common_path"]:
                    d.line(
                        [
                            xy(a + x + 0.5, b + y + 0.5)
                            for x, y in result[k]["common_path"]
                        ],
                        width=4,
                        fill="#277a68",
                    )
                for x, y in rings[k]:
                    u, v = xy(a + x + 0.5, b + y + 0.5)
                    d.ellipse((u - 7, v - 7, u + 7, v + 7), outline="#ab663d", width=3)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)
