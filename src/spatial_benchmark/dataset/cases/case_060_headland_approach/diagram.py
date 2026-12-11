"""Draw a private bird's-eye view of the walks and candidate bell mounts."""

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from .geometry import World, evaluate, target

COLORS = {
    "A": "#265e68",
    "B": "#a25537",
    "C": "#4a753d",
    "D": "#795c91",
}


def draw_text(_case: Any, config: World, output: Path) -> None:
    world = config["worlds"]["base"]
    analysis = evaluate(world)
    image = Image.new("RGB", (1300, 960), "#efead9")
    draw = ImageDraw.Draw(image)
    text = ImageFont.truetype("DejaVuSans.ttf", 22)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    x0, y0, zoom = 648, 465, 51

    def xy(point: tuple[float, float] | list[float]) -> tuple[float, float]:
        return (x0 + point[0] * zoom, y0 - point[1] * zoom)

    for i in range(-11, 12):
        draw.line([xy((i, -8)), xy((i, 7))], fill="#d8d3c6")
        if -7 <= i <= 7:
            draw.line([xy((-11, i)), xy((11, i))], fill="#d8d3c6")

    draw.rectangle(
        [xy((-5, 1.36)), xy((5, -1.36))], fill="#beb8a6", outline="#6b6f66", width=3
    )
    station = world["station"]
    for x in station["post_x"]:
        u, v = xy((x, station["post_y"]))
        draw.ellipse(
            (u - 11, v - 11, u + 11, v + 11), fill="#c88d3e", outline="#3b3931", width=2
        )
    u, v = xy(target(world))
    draw.ellipse((u - 5, v - 5, u + 5, v + 5), fill="#1c2422")
    a, b = xy((0, -1.36)), xy((0, 1.36))
    draw.line([a, b], width=5, fill="#38837f")

    for label, points in world["walks"].items():
        color = COLORS[label]
        mapped = [xy(p) for p in points]
        draw.line(mapped, width=5, fill=color)
        for u, v in mapped:
            draw.ellipse((u - 6, v - 6, u + 6, v + 6), fill=color)
        start_x, start_y = mapped[0]
        draw.text((start_x - 14, start_y + 11), label, fill=color, font=title)
        for leg in analysis["walks"][label]["legs"]:
            if 0 < leg["closest_line_t"] < 1:
                foot = xy(leg["closest_line_point"])
                u, v = foot
                draw.line([foot, xy(target(world))], fill=color, width=2)
                draw.ellipse((u - 8, v - 8, u + 8, v + 8), outline=color, width=2)

    draw.text(
        (28, 28), "Headland approach  |  Private level plan", font=title, fill="#253b39"
    )
    draw.text(
        (28, 904),
        "Filled bell base is selected. Thin lines reach the interior perpendicular feet.",
        font=text,
        fill="#253b39",
    )
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "world-review.png")
