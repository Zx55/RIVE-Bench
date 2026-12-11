"""Draw the private projected rectangular shadow pairs and four beds."""

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from .geometry import World, evaluate


def draw_text(_case: Any, config: World, output: Path) -> None:
    world = config["worlds"]["base"]
    result = evaluate(world)
    img = Image.new("RGB", (1260, 870), "#ece9dd")
    draw = ImageDraw.Draw(img)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 31)
    face = ImageFont.truetype("DejaVuSans.ttf", 22)
    draw.text(
        (30, 30),
        "Nursery shade fraction | Private site plan",
        font=title,
        fill="#263e36",
    )

    def box(v: list[float]) -> tuple[float, float, float, float]:
        a, b, c, d = v
        return 638 + a * 107, 436 - d * 107, 638 + c * 107, 436 - b * 107

    for k, r in world["trays"].items():
        draw.rectangle(box(r), fill="#cab99e", outline="#594f39", width=3)
    for v, color in zip(result["footprints"], ("#82704b", "#4f7866"), strict=True):
        draw.rectangle(box(v), outline=color, width=6)
    for k, v in world["trays"].items():
        x, y, _, _ = box(v)
        fraction = result["options"][k]["union_fraction"]
        draw.text((x + 15, y + 11), f"{k}  {fraction:.1%}", font=title, fill="#293938")
    draw.text(
        (30, 808),
        "Brown outline is the upper board shadow. Green outline is the lower board shadow.",
        font=face,
        fill="#263e36",
    )
    output.mkdir(parents=True, exist_ok=True)
    img.save(output / "world-review.png")
