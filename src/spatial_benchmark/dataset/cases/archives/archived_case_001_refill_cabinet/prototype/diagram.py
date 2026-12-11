"""Private plan generated from the Blender and Lean layout."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.artifacts import write_json
from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.archives.archived_case_001_refill_cabinet.layout import (
    centres,
    world_verdicts,
)


def draw_plan(case: CaseDefinition, layout: Record, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (916, 755), "#f5f4ed")
    draw = ImageDraw.Draw(image)

    def pixel(x: float, y: float) -> tuple[float, float]:
        return 460 + 212 * x, 245 - 212 * y

    draw.text((55, 22), f"{case.title}  |  Private bird’s-eye view", fill="#263b34")
    (x0, y0, _), (x1, y1, _) = layout["cabinet"]
    draw.rectangle((pixel(x0, y1), pixel(x1, y0)), fill="#556b63")
    for x in layout["bay_dividers_x"]:
        draw.line((pixel(x, 0.76), pixel(x, -2.15)), fill="#9ea29b", width=2)

    base = layout["variants"]["base"]
    target = world_verdicts(layout)["base"]["target_bay"]
    for i, x in enumerate(centres(layout), 1):
        blue = "blue" if base["blue_caps"][i - 1] else "ivory"
        shape = "round loop" if base["round_handles"][i - 1] else "bar"
        draw.text(pixel(x, 0.5), f"Bay {i}", anchor="mm", fill="white")
        draw.text(pixel(x, 0.32), f"{blue} cap + {shape}", anchor="mm", fill="white")
        draw.line(
            (pixel(x, 0), pixel(x, -2.15)),
            fill="#16805b" if i == target else "#90978f",
            width=4 if i == target else 1,
        )
    radius = layout["marker_radius"]
    for letter, (x, y) in base["markers"].items():
        draw.ellipse(
            (pixel(x - radius, y + radius), pixel(x + radius, y - radius)),
            fill="#db9d47",
            outline="#362f24",
            width=2,
        )
        draw.text(pixel(x, y), letter, anchor="mm", fill="#202729")
    x = centres(layout)[target - 1]
    draw.line((pixel(x, 0), pixel(x, -2.15)), fill="#16805b", width=3)
    draw.text(
        (55, 714),
        "The green line extends perpendicular to the cabinet front.",
        fill="#263b34",
    )
    image.save(output / "bev.png")
    write_json(output / "layout.json", layout)
