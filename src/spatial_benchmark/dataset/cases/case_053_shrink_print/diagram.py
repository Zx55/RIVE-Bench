"""Draw the private shrink geometry at the shared authoring text stage."""

from pathlib import Path
from math import cos, pi, sin

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import Point, margins, plate_polygon, perp, shrink, unit

TONE = {"A": "#ab843f", "B": "#5b93a9", "C": "#a45f57", "D": "#6d8d66"}


def chart(point: Point, center: Point, scale: float) -> Point:
    return center[0] + point[0] * scale, center[1] - point[1] * scale


def draw(_case: CaseDefinition, layout: Record, root: Path) -> None:
    image = Image.new("RGB", (1500, 790), "#efebde")
    pen = ImageDraw.Draw(image)
    head = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    small = ImageFont.truetype("DejaVuSans.ttf", 19)
    ink = "#283934"
    pen.text((38, 30), "Shrink print · private metric layout", fill=ink, font=head)
    pen.text(
        (40, 82),
        "Unheated circle outlines  |  contracted ellipses  |  inset plate boundaries",
        fill=ink,
        font=small,
    )
    state = layout["worlds"]["base"]
    stats = margins(state)
    u = unit(tuple(state["material_u"]))
    v = perp(u)
    anchors = [(365, 337), (1115, 337), (365, 605), (1115, 605)]
    for label, p in zip("ABCD", anchors, strict=True):
        panel = state["plates"][label]
        dot_x, dot_y, radius = state["dots"][label]
        pivot = tuple(panel["center"])

        def local(q: Point) -> Point:
            return chart((q[0] - pivot[0], q[1] - pivot[1]), p, 0.57)

        pen.polygon(
            [local(x) for x in plate_polygon(panel)],
            fill="#e5e4c8",
            outline="#6d806d",
            width=3,
        )
        knots = [i * 2 * pi / 72 for i in range(73)]
        old = [(dot_x + radius * cos(t), dot_y + radius * sin(t)) for t in knots]
        new = [shrink(q, u, v, state["factors"]) for q in old]
        pen.line([local(x) for x in old], fill="#66665c", width=2)
        pen.polygon(
            [local(x) for x in new], fill=TONE[label], outline="#37584e", width=2
        )
        val = stats[label]["nominal_margin_mm"]
        pen.text(
            (p[0] - 207, p[1] - 166), f"{label}   {val:+.1f} mm", fill=ink, font=small
        )
    root.mkdir(parents=True, exist_ok=True)
    image.save(root / "world-review.png")
