"""Draw the private exact section and its template in the text authoring stage."""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import Record


def draw(root: Path, layout: Record) -> None:
    root.mkdir(parents=True, exist_ok=True)
    size, pad = 720, 64
    pixels_per_unit = (size - 2 * pad) / 12
    p = (np.arange(size - 2 * pad) + 0.5) / pixels_per_unit
    x, y = np.meshgrid(p, 12 - p)
    a, b, c = layout["lower_plane"]
    d, e, f = layout["upper_plane"]
    cut = layout["cut_z"]
    colors = np.array([(180, 110, 84), (51, 135, 186), (228, 218, 191)], dtype=np.uint8)
    index = np.where(
        cut < a + b * x + c * y, 0, np.where(cut > d + e * x + f * y, 2, 1)
    )
    image = Image.new("RGB", (size, size), "#323b42")
    image.paste(Image.fromarray(colors[index]), (pad, pad))
    mark = ImageDraw.Draw(image)
    for letter, (x0, x1, y0, y1) in layout["panel_bounds"].items():
        rect = (
            pad + x0 * pixels_per_unit,
            pad + (12 - y1) * pixels_per_unit,
            pad + x1 * pixels_per_unit,
            pad + (12 - y0) * pixels_per_unit,
        )
        mark.rectangle(rect, outline="white", width=3)
        mark.text(
            ((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2),
            letter,
            fill="white",
            anchor="mm",
            stroke_width=1,
            stroke_fill="#222b33",
        )
    for source in layout["witnesses"]:
        a, b = source["xy"]
        px, py = pad + a * pixels_per_unit, pad + (12 - b) * pixels_per_unit
        mark.ellipse((px - 4, py - 4, px + 4, py + 4), fill="#efaf4f", outline="black")
        mark.text(
            (px - 15 if a == 12 else px + 13, py),
            source["id"],
            fill="white",
            anchor="rm" if a == 12 else "lm",
            stroke_width=1,
            stroke_fill="#222b33",
        )
    image.save(root / "private-section.png")
    (root / "geometry.json").write_text(json.dumps(layout, indent=2) + "\n")
