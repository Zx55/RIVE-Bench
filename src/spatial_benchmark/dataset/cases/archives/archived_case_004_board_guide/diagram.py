"""Private schematic of the signed depth cues and thick plan guide."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    image = Image.new("RGB", (1056, 710), "#f5f2eb")
    draw = ImageDraw.Draw(image)
    draw.text((35, 24), case.title, fill="#23221f", font_size=30)
    draw.text(
        (35, 68),
        "Author-only plan · customer edge at top",
        fill="#514538",
        font_size=15,
    )

    def convert(x: int, y: int) -> tuple[float, float]:
        return 58 + (x + 1020) * 0.46, 138 + (y + 250) * 0.58

    colors = {"teal": "#31726c", "walnut": "#815339", "beech": "#ceaa76"}
    world = layout["worlds"]["base"]
    for rank, (name, y) in enumerate(
        zip(world["front_to_back"], layout["grooves_mm"], strict=True), 1
    ):
        left, right = layout["boards"][name]["x_mm"]
        draw.line((convert(-1020, y), convert(1000, y)), fill="#c7b9a7", width=2)
        draw.line((convert(left, y), convert(right, y)), fill=colors[name], width=12)
        draw.text(
            convert(-1010, y + 18), f"{rank}  {name}", fill="#403327", font_size=15
        )

    fx0, fx1 = layout["guide_x_mm"]
    for letter, (lo, hi) in world["openings_mm"].items():
        draw.rectangle((convert(fx0, lo), convert(fx1, hi)), outline="#3b5260", width=2)
        draw.text(
            convert(fx1 + 18, (lo + hi) // 2 - 12), letter, fill="#283638", font_size=17
        )
    pin = convert(*layout["pin_mm"])
    dimple = convert(layout["dimple_x_mm"], layout["grooves_mm"][1])
    draw.line((pin, dimple), fill="#13262d", width=3)
    for x, y in (pin, dimple):
        draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill="#c29337")

    draw.text(
        (35, 658),
        "The rack holds the boards for both front crops. The guide is installed after removal.",
        fill="#5c4b3d",
        font_size=15,
    )
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "world-review.png")
