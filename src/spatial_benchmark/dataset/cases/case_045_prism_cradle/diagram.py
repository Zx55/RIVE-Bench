"""Render a local private plan using the same staging metrics as the camera pool."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .layout import OPTIONS, PHASES, PORTS
from .optics import ray_report
from .verification.recipe import world_metrics


def transform(
    point: tuple[float, float], origin: tuple[float, float], scale: float
) -> tuple[float, float]:
    return origin[0] + point[0] * scale, origin[1] - point[1] * scale


def draw(_case: CaseDefinition, layout: Record, root: Path) -> None:
    font = ImageFont.truetype("DejaVuSans.ttf", 19)
    bold = ImageFont.truetype("DejaVuSans-Bold.ttf", 34)
    image = Image.new("RGB", (1390, 924), (241, 237, 222))
    pen = ImageDraw.Draw(image)
    pen.text(
        (46, 33), "Prism cradle · private metric layout", font=bold, fill=(32, 34, 34)
    )
    node = layout["worlds"]["base"]
    for phase, origin, color in zip(
        PHASES,
        ((200, 308), (896, 308)),
        ("sienna", "teal"),
        strict=True,
    ):
        pen.text(
            transform((-93, 113), origin, 1.7),
            f"{phase.capitalize()} optical map",
            font=font,
            fill=color,
        )
        trace = ray_report(layout, node, phase)
        for port in PORTS:
            start = tuple(layout["port_centers"][port])
            end = tuple(trace["ports"][port]["primary_hit_xyz_mm"][:2])
            a, b = [transform(point, origin, 1.7) for point in (start, end)]
            pen.line([a, b], fill=color, width=4)
            pen.ellipse((a[0] - 6, a[1] - 6, a[0] + 6, a[1] + 6), fill=color)
            pen.ellipse(
                (b[0] - 5, b[1] - 5, b[0] + 5, b[1] + 5), outline=color, width=3
            )
            pen.text((a[0] + 7, a[1] + 5), port, fill=(33, 38, 37), font=font)
        reference = tuple(trace["ports"]["REF"]["primary_hit_xyz_mm"][:2])
        left, right = [
            transform(tuple(pt), origin, 1.7)
            for pt in (layout["reference_input"], reference)
        ]
        pen.line([left, right], width=3, fill="firebrick")
        pen.ellipse(
            (right[0] - 5, right[1] - 5, right[0] + 5, right[1] + 5), fill="firebrick"
        )
        pen.text((left[0] - 4, left[1] + 12), "Reference", fill="firebrick", font=font)

    metrics = world_metrics(layout, "base")
    for letter, x in zip(OPTIONS, (184, 520, 856, 1192), strict=True):
        chart = (x, 716)
        triangle = [
            transform(tuple(p), chart, 1.33) for p in node["foot_triangles"][letter]
        ]
        passed = letter in metrics["answer"]
        color = "teal" if passed else "firebrick"
        pen.polygon(triangle, fill=(218, 210, 189), outline=color, width=4)
        for px, py in triangle:
            pen.ellipse(
                (px - 6, py - 6, px + 6, py + 6), fill="darkgoldenrod", outline="black"
            )
        for name in PORTS:
            px, py = transform(tuple(layout["port_centers"][name]), chart, 1.33)
            ink = "firebrick" if name == node["active_port"] else (227, 223, 205)
            pen.ellipse((px - 6, py - 6, px + 6, py + 6), fill=ink, outline="black")
        margin = metrics["signed_edge_margin_mm"][letter]
        pen.text((x - 65, 862), f"{letter} {margin:+.2f} mm", fill=color, font=font)
    root.mkdir(parents=True, exist_ok=True)
    image.save(root / "world-review.png")
