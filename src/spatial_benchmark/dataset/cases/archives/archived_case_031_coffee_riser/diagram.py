"""Private plan of the footprint and full disc boundaries."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record


def draw(_case: CaseDefinition, plan: Record, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (1040, 640), "#f0eade")
    canvas = ImageDraw.Draw(im)

    def point(x: float, y: float) -> tuple[int, int]:
        return round(520 + 696 * x), round(327 - 696 * y)

    x0, x1, y0, y1 = plan["riser"]["outer"]
    canvas.rectangle((*point(x0, y1), *point(x1, y0)), outline="#a6977d", width=5)
    x0, x1, y0, y1 = plan["riser"]["cutout"]
    canvas.rectangle((*point(x0, y1), *point(x1, y0)), outline="#6a8076", width=8)
    for u, v in plan["riser"]["feet"]:
        x, y = point(u, v)
        rad = round(plan["riser"]["foot_radius"] * 696)
        canvas.ellipse((x - rad, y - rad, x + rad, y + rad), outline="#786b53", width=3)
    for label, cap in plan["caps"].items():
        x, y = point(*cap["center"])
        r = round(cap["radius"] * 696)
        canvas.ellipse((x - r, y - r, x + r, y + r), outline="#605341", width=4)
        canvas.text((x - 4, y - 4), label, fill="#3e392f")
    im.save(directory / "world-review.png")
