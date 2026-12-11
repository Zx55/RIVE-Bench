"""Build private diagrams and solver-view contact sheets."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_007_watering_wand.layout import (
    RING_IDS,
    V2,
    WORLDS,
    geometry,
    mirror_hit,
    option_answers,
)

EYES = ((128, 72, 34), (81, 86, 169), (66, 133, 60), (170, 82, 119))
TAG = (176, 84, 213)


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)


def dot(
    draw: ImageDraw.ImageDraw, point: V2, radius: float, color: tuple[int, int, int]
) -> None:
    x, y = point
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)


def plan_point(point: V2) -> V2:
    return 80 + (point[0] + 2.25) * 62, 125 + (8.9 - point[1]) * 62


def polyline(
    draw: ImageDraw.ImageDraw, points: list[V2], color: tuple[int, int, int], width: int
) -> None:
    draw.line([plan_point(p) for p in points], fill=color, width=width)


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    if layout != geometry():
        raise ValueError(
            "The plan must visualize the case's complete optical geometry."
        )
    case_output = output / case.id
    case_output.mkdir(parents=True, exist_ok=True)
    canvas = Image.new("RGB", (1250, 860), (250, 246, 230))
    draw = ImageDraw.Draw(canvas)
    draw.text(
        (52, 41),
        "Private plan · Watering-wand inspection",
        fill=(37, 57, 47),
        font=font(32),
    )
    draw.text(
        (53, 83),
        "Plan view at 1 m tile spacing. The altitude is recovered separately from the measured vertical ray offsets.",
        fill=(73, 87, 66),
        font=font(18),
    )
    for x in range(-2, 10):
        polyline(draw, [(x, -2.2), (x, 8.35)], (212, 202, 173), 2)
        px, py = plan_point((x, -2.18))
        draw.text((px + 3, py + 3), str(x), fill=(105, 92, 68), font=font(15))
    for y in range(-2, 9):
        polyline(draw, [(-2.15, y), (9.55, y)], (212, 202, 173), 2)
        px, py = plan_point((-2.32, y))
        draw.text((px - 20, py + 3), str(y), fill=(105, 92, 68), font=font(15))
    world = WORLDS["base"]
    ray_colors = ((47, 134, 141), (183, 112, 38))
    for i, hood in enumerate(world.hoods):
        bounce = mirror_hit(world.tag, hood)
        polyline(draw, [hood.center, bounce[:2], world.tag[:2]], ray_colors[i], 4)
        dot(draw, plan_point(hood.center), 8, ray_colors[i])
        u, v = plan_point(hood.center)
        draw.text((u - 2, v + 11), f"Hood {i + 1}", fill=ray_colors[i], font=font(17))
        ends = [
            (side, hood.plane) if i == 0 else (hood.plane, side) for side in hood.span
        ]
        polyline(draw, ends, ray_colors[i], 10)

    for i, eye in enumerate(world.sockets):
        u, v = plan_point(eye[:2])
        dot(draw, (u, v), 9, EYES[i])
        draw.text((u - 6, v - 34), RING_IDS[i], fill=EYES[i], font=font(22))
    point = plan_point(world.tag[:2])
    dot(draw, point, 11, TAG)
    draw.text(
        (point[0] + 16, point[1] + 7),
        "Violet clasp",
        fill=(128, 45, 148),
        font=font(19),
    )

    alt_names = (
        ("omit1", "First bearing or first survey missing"),
        ("omit2", "Second bearing or second survey missing"),
    )
    for name, description in alt_names:
        p = plan_point(WORLDS[name].tag[:2])
        dot(draw, p, 5, (192, 122, 208))
        y = 344 if name == "omit1" else 490
        draw.line((p, (855, y + 9)), fill=(192, 122, 208), width=1)
        draw.text((864, y), description, fill=(101, 50, 118), font=font(16))
        draw.text(
            (864, y + 27),
            f"Feasible result {', '.join(option_answers(WORLDS[name]))}",
            fill=(101, 50, 118),
            font=font(16),
        )
    draw.text((863, 176), "Coverage mechanism 02", fill=(67, 78, 63), font=font(22))
    draw.text(
        (864, 212),
        "Two independent one-bounce returns",
        fill=(67, 78, 63),
        font=font(18),
    )
    draw.text(
        (864, 240), "Four 3D tether comparisons", fill=(67, 78, 63), font=font(18)
    )
    canvas.save(case_output / "text-prototype.png")
