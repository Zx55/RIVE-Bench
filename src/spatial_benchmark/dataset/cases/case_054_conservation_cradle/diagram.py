"""Draw the registered fixture contacts and the four offset comparisons."""

from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import audit

Point = tuple[float, float]


def draw_layout(
    canvas: ImageDraw.ImageDraw,
    transform: Callable[[Point], tuple[int, int]],
    world: Record,
    candidate: str,
) -> None:
    half_x, half_y = world["plate_half_extents_m"]
    corner = world["plate_corner_chamfer_m"]
    footprint = [
        (-half_x, -half_y),
        (half_x, -half_y),
        (half_x, half_y),
        (-half_x + corner, half_y),
        (-half_x, half_y - corner),
    ]
    canvas.polygon(
        [transform(point) for point in footprint],
        fill="#dfccaa",
        outline="#524b37",
        width=2,
    )
    canvas.line([transform((-half_x, 0)), transform((half_x, 0))], fill="#777060")
    canvas.line([transform((0, -half_y)), transform((0, half_y))], fill="#777060")
    west, south = world["old"]["west_y"], world["old"]["south_x"]
    right, top = world["choices"][candidate]
    radius = world["roller_radius_m"]
    for (x, y), col in (
        ((-half_x - radius, west), "#556f63"),
        ((south, -half_y - radius), "#556f63"),
        ((half_x + radius, right), "#b8954e"),
        ((top, half_y + radius), "#b8954e"),
    ):
        canvas.ellipse(
            [transform((x - radius, y + radius)), transform((x + radius, y - radius))],
            fill=col,
            outline="#353c31",
            width=2,
        )


def draw_text(_case: CaseDefinition, config: Record, out: Path) -> None:
    world = config["worlds"]["base"]
    outcome = audit(world)
    out.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (980, 750), "#f3f0e7")
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("DejaVuSans.ttf", 18)
    bold = ImageFont.truetype("DejaVuSans-Bold.ttf", 22)
    d.text(
        (37, 24),
        "Conservation cradle · Registered roller contacts",
        fill="#30372e",
        font=bold,
    )
    for index, (letter, row) in enumerate(outcome["rows"].items()):
        cx = 255 + 470 * (index % 2)
        cy = 234 + 334 * (index // 2)

        def coordinates(position: Point) -> tuple[int, int]:
            return round(cx + position[0] * 123), round(cy - position[1] * 123)

        draw_layout(d, coordinates, world, letter)
        status = (
            "No nonzero initial motion"
            if row["jammed"]
            else "Clockwise plus translation"
        )
        d.text((cx - 177, cy - 148), f"{letter}    {status}", fill="#30372e", font=bold)
        horizontal = row["right_minus_left_y"]
        vertical = row["bottom_minus_top_x"]
        d.text(
            (cx - 180, cy + 151),
            f"Opposed offsets    {horizontal:+.2f} m    {vertical:+.2f} m",
            fill="#434b3d",
            font=font,
        )
    im.save(out / "world-review.png")
