"""Draw the private geometric construction for the private text-stage review."""

from math import pi
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .geometry import WORLDS, orbital_point

PATCH_RGB = {
    "A": (103, 84, 158),
    "B": (159, 85, 47),
    "C": (69, 116, 88),
    "D": (53, 100, 141),
}


def draw_plan(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    out = Image.new("RGB", (1520, 850), (240, 235, 217))
    d = ImageDraw.Draw(out)
    fnt = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    font = ImageFont.truetype(fnt, 26)
    minor = ImageFont.truetype(fnt, 19)
    ink = (38, 48, 46)
    d.text(
        (760, 45),
        "Small rim contact through the first material return",
        fill=ink,
        font=font,
        anchor="mm",
    )
    titles = [("Base", "base"), ("Shorter axle control", "3")]
    for col, (title, key) in enumerate(titles):
        center_x, center_y = 680 + 760 * col, 455
        span = 143
        box = (20 + 755 * col, 89, 740 + 755 * col, 782)
        d.rounded_rectangle(box, 14, (228, 224, 207), (146, 149, 132), 3)
        d.text((center_x - 293, 123), title, fill=ink, font=font, anchor="mm")

        def point(x: float, y: float) -> tuple[float, float]:
            return center_x + x * span, center_y - y * span

        state = WORLDS[key]
        radius, advance, _ = state.slip_free()
        x, y = point(-radius, 0)
        r = radius * span
        d.ellipse((x - r, y - r, x + r, y + r), None, (133, 143, 130), 2)
        d.line(
            [point(*orbital_point(radius, advance * k / 150)) for k in range(151)],
            (39, 112, 69),
            6,
        )
        d.line((point(-radius, 0), point(0, 0)), fill=(99, 109, 95), width=2)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(49, 59, 51))
        d.text((x, y + 33), "virtual apex", fill=ink, font=minor, anchor="mm")
        for k, p in state.patches().items():
            u, v = point(p.x, p.y)
            rad = p.radius * span
            d.ellipse(
                (u - rad, v - rad, u + rad, v + rad),
                fill=PATCH_RGB[k],
                outline=(70, 74, 59),
                width=2,
            )
            d.text((u, v), k, fill="white", font=font, anchor="mm")
        x, y = point(0, 0)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(204, 159, 58))
        d.text((x - 5, y + 30), "toe", fill=ink, font=minor, anchor="mm")
        d.text(
            (center_x - 293, 753),
            f"Orbit radius {radius:.2f} m   ·   first return {advance * 180 / pi:.1f}°",
            fill=ink,
            font=minor,
            anchor="mm",
        )
    out.save(path)
