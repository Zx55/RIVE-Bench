"""Author-only plan of two feasible past stand positions."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_033_potting_stand.layout import (
    FEET,
    POT_CENTERS,
    SCALE,
    WORLDS,
    on_table,
)


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    image = Image.new("RGB", (1140, 678), "#f7f4ec")
    draw = ImageDraw.Draw(image)
    draw.text((30, 22), case.title, fill="#283128", font_size=36)
    draw.text(
        (30, 75),
        "Author plan · Former contact pattern and hanging ring",
        fill="#445647",
        font_size=22,
    )
    colors = ["#b6694d", "#4979a3", "#c6b38e", "#7ba180"]
    for key, origin in (("base", 286), ("turned", 854)):
        spec = WORLDS[key]
        draw.rounded_rectangle(
            (origin - 262, 117, origin + 262, 565),
            radius=15,
            fill="#e3d0b0",
            outline="#877052",
            width=2,
        )
        for (x, y), color in zip(POT_CENTERS.values(), colors, strict=True):
            u, v = origin + 4 * x, 340 + 4 * y
            draw.ellipse((u - 35, v - 35, u + 35, v + 35), fill=color)
        markers = [
            (origin + 4 * x / SCALE, 340 + 4 * y / SCALE)
            for x, y in (on_table(spec.rotation, point) for point in FEET)
        ]
        draw.polygon(markers, outline="#42687a", width=4)
        for u, v in markers:
            draw.ellipse((u - 13, v - 13, u + 13, v + 13), outline="#42687a", width=6)
        tx, ty = on_table(spec.rotation, spec.clasp)
        x, y = origin + 4 * tx / SCALE, 340 + 4 * ty / SCALE
        draw.ellipse((x - 11, y - 11, x + 11, y + 11), fill="#bb8a2a")
        draw.text((x + 18, y - 9), "Former hanging ring", fill="#524b31", font_size=15)
        draw.text(
            (origin - 170, 596),
            f"{key} · outcome {layout['worlds'][key]['answer']}",
            fill="#283128",
            font_size=24,
        )
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "world-review.png")
