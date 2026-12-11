"""Create the private mounting plan for the text authoring stage."""

import json
from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import Record

from .geometry import reference

COLORS = {"coral": "#e2684f", "blue": "#4888e3", "green": "#90be5d", "ivory": "#eadfc8"}


def draw(output: Path, layout: Record) -> None:
    output.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (700, 560), "#273531")
    mark = ImageDraw.Draw(img)
    middle_x, middle_y, scale = 320, 280, 135
    mark.text((60, 34), "Pavilion mount plan, author only", fill="white")
    mark.line(
        (middle_x - scale, middle_y, middle_x + scale, middle_y),
        fill="#8ba79f",
        width=12,
    )
    mark.line(
        (middle_x, middle_y - scale, middle_x, middle_y + scale),
        fill="#b7beb4",
        width=10,
    )
    for color, (x, y, z) in reference("base").items():
        p = middle_x + scale * x
        q = middle_y - scale * y
        mark.ellipse((p - 14, q - 14, p + 14, q + 14), fill=COLORS[color])
        mark.text(
            (p + 23, q),
            f"{color}, {'high' if z > 0 else 'low'}",
            fill="white",
            anchor="lm",
        )
    mark.text(
        (60, 500),
        "Paired rods carry fixed centers above the shared pier.",
        fill="white",
    )
    img.save(output / "private-mount-plan.png")
    (output / "geometry.json").write_text(json.dumps(layout, indent=2) + "\n")
