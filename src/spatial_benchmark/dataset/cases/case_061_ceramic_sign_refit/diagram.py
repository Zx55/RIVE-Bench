"""Draw the refitted glazed stripes in the recovered physical order."""

from math import pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import OPTIONS, boundary, refit


def draw(_case: CaseDefinition, layout: Record, root: Path) -> None:
    node = layout["worlds"]["base"]
    (order,) = refit(node)
    result = Image.new("RGB", (1400, 700), "#ece3cc")
    ink = ImageDraw.Draw(result)
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    label = ImageFont.truetype("DejaVuSans.ttf", 22)
    ink.text(
        (44, 33), "Ceramic sign · fitted stripe seams", font=heading, fill="#193b36"
    )
    k, x0, y0 = 1.72, 193, 619
    w, h = node["tile_width"], node["height"]
    for i, name in enumerate(order):
        x = x0 + i * w * k
        ink.rectangle((x, y0 - h * k, x + w * k, y0), fill="#e9d8ae", outline="#887e63")
        ink.text(
            (x + w * k / 2, y0 + 15), name, font=label, anchor="mt", fill="#193b36"
        )
    for letter in OPTIONS:
        for i, name in enumerate(order):
            a, b = (
                boundary(letter, q, node) for q in node["face_stripes"][name][letter]
            )
            points = []
            for j in range(70):
                t = j / 69
                yy = a + (b - a) * (3 * t**2 - 2 * t**3) + 3 * sin(pi * t) ** 2
                points.append((x0 + (i + t) * w * k, y0 - yy * k))
            ink.line(
                points, fill="#205b50", width=round(2 * k * node["stripe_halfwidth"])
            )
        for x, side, ends in ((x0, -1, "starts"), (x0 + len(order) * w * k, 1, "ends")):
            y = y0 - boundary(letter, node[ends][letter], node) * k
            ink.line(
                (x, y, x + side * 68, y),
                fill="#205b50",
                width=round(2 * k * node["stripe_halfwidth"]),
            )
            ink.text(
                (x + side * 89, y), letter, font=label, fill="#193b36", anchor="mm"
            )
    root.mkdir(parents=True, exist_ok=True)
    result.save(root / "world-review.png")
