"""Generate a metric top plan and the two old section lines."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import floor_hit, tide_line


def transform(
    x: float, y: float, origin: tuple[float, float], scale: float
) -> tuple[float, float]:
    return origin[0] + scale * x, origin[1] - scale * y


def draw(_case: CaseDefinition, layout: Record, root: Path) -> None:
    scene = layout["worlds"]["base"]
    result = Image.new("RGB", (1260, 968), "#f3eddd")
    pen = ImageDraw.Draw(result)
    bold = ImageFont.truetype("DejaVuSans-Bold.ttf", 32)
    subtitle = ImageFont.truetype("DejaVuSans.ttf", 19)
    pen.text(
        (47, 31),
        "Old tide-mark trough · private metric layout",
        fill="#343a37",
        font=bold,
    )
    origin = (624, 340)
    scale = 280
    a, b = transform(-0.8, 0.8, origin, scale), transform(0.8, -0.8, origin, scale)
    pen.rectangle((*a, *b), fill="#e4e2d3", outline="#4d655d", width=5)
    colors = {"A": "#a67453", "B": "#78914d", "C": "#507a8c", "D": "#8a6b96"}
    for letter, (x0, y0, x1, y1) in scene["floor_patches"].items():
        a, b = transform(x0, y1, origin, scale), transform(x1, y0, origin, scale)
        pen.rectangle((*a, *b), fill=colors[letter], outline="#283e35", width=2)
        xyz = scene["hanger_eye_centers"][letter]
        start = transform(xyz[0], xyz[1], origin, scale)
        end = transform(*floor_hit(xyz, scene["historical_water_plane"]), origin, scale)
        ink = "#2d6f59" if letter != "B" else "#a03933"
        pen.line([start, end], fill=ink, width=5)
        for p, q in (start, end):
            pen.ellipse((p - 6, q - 6, p + 6, q + 6), fill=ink)
        pen.text(
            (start[0] - 30, start[1] - 24),
            f"{letter} {xyz[2]:.3g} m",
            font=subtitle,
            fill="#343a37",
        )
    for face, x in (("front", 345), ("side", 906)):
        panel, scale = (x, 872), 247
        a, b = transform(-0.8, 1.08, panel, scale), transform(0.8, 0, panel, scale)
        pen.rectangle((*a, *b), fill="#d9dfd7", outline="#4d655d", width=3)
        height, signed = tide_line(scene, face)
        ends = [transform(u, height + u * signed, panel, scale) for u in (-0.8, 0.8)]
        pen.line(ends, fill="#ad8146", width=6)
        pen.text(
            (x - 136, 906),
            f"{face.capitalize()} section · {signed:+.3f} rise per span",
            font=subtitle,
            fill="#343a37",
        )
    root.mkdir(parents=True, exist_ok=True)
    result.save(root / "world-review.png")
