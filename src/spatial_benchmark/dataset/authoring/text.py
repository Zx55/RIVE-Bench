"""Default private BEV for box-based floor plans."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.diagram import INK
from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record


def draw_floor_plan(
    case: CaseDefinition,
    layout: Record,
    output: Path,
    *,
    paths: dict[str, tuple[tuple[float, float], ...]] | None = None,
) -> None:
    canvas = Image.new("RGB", (1200, 820), "#faf9f5")
    draw = ImageDraw.Draw(canvas)
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    body = ImageFont.truetype("DejaVuSans.ttf", 17)

    regions = layout["regions"]
    x0 = min(region["corners"][0][0] for region in regions)
    y0 = min(region["corners"][0][1] for region in regions)
    x1 = max(region["corners"][1][0] for region in regions)
    y1 = max(region["corners"][1][1] for region in regions)
    scale = min(1090 / (x1 - x0), 685 / (y1 - y0))

    def pixel(x: float, y: float) -> tuple[float, float]:
        return 55 + (x - x0) * scale, 780 - (y - y0) * scale

    draw.text((45, 28), case.title, fill=INK, font=heading)
    draw.text((45, 65), "Private floor plan and source cameras", fill=INK, font=body)

    for region in regions:
        (left, bottom), (right, top) = region["corners"]
        draw.rectangle((*pixel(left, top), *pixel(right, bottom)), fill="#e8e5da")
        draw.text(
            pixel((left + right) / 2, (bottom + top) / 2),
            region["id"].replace("-", " ").title(),
            fill=INK,
            font=body,
            anchor="mm",
        )
    for box in layout["boxes"]:
        x, y, z = box["center"]
        width, depth, height = box["size"]
        if box["kind"] == "floor":
            continue
        if box["kind"] == "wall" and not z - height / 2 <= 1.2 <= z + height / 2:
            continue
        fill = {"wall": "#756952", "furniture": "#a9896c"}.get(box["kind"], "#ab832f")
        draw.rectangle(
            (
                *pixel(x - width / 2, y + depth / 2),
                *pixel(x + width / 2, y - depth / 2),
            ),
            fill=fill,
        )
    for color, path in (paths or {}).items():
        draw.line([pixel(*point) for point in path], fill=color, width=4)
    for view in case.views("prototype"):
        x, y = pixel(*view.eye[:2])
        draw.line(((x, y), pixel(*view.look_at[:2])), fill="#347b92", width=2)
        draw.ellipse((x - 9, y - 9, x + 9, y + 9), fill="#347b92")
        draw.text((x, y), str(view.id), fill="white", anchor="mm")

    output.mkdir(parents=True, exist_ok=True)
    canvas.save(output / "text-prototype.png")
