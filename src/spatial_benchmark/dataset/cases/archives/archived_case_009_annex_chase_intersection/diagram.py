"""Draw source-independent plan and elevation for private layout review."""

from PIL import Image, ImageDraw, ImageFont

from pathlib import Path
from typing import Any

from .geometry import World, alternative, endpoints, evaluate


def draw_text(_case: Any, config: World, output: Path) -> None:
    w = config["worlds"]["base"]
    alt = alternative(w, "06")
    image = Image.new("RGB", (1440, 920), "#ede8dc")
    d = ImageDraw.Draw(image)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    normal = ImageFont.truetype("DejaVuSans.ttf", 18)
    palette = {"A": "#a2673d", "B": "#316884", "C": "#a84d40", "D": "#6b5497"}
    d.text(
        (30, 23),
        "Annex service chase  |  Private plan and elevation",
        font=title,
        fill="#263739",
    )
    for pane, axis in ((0, 1), (1, 2)):
        x0, y0 = (70 + pane * 710, 700)

        def chart(p: tuple[float, float, float]) -> tuple[float, float]:
            return (x0 + p[0] * 62, y0 - p[axis] * 91)

        d.text(
            (x0, y0 - 600),
            "Plan  X–Y" if axis == 1 else "Elevation  X–Z",
            font=title,
            fill="#2d4747",
        )
        for x in range(10):
            d.line(
                [chart((x, -1.8, -1.8)), chart((x, 5.2, 5.2))], fill="#d1cdc2", width=1
            )
        for h in range(-1, 6):
            d.line([chart((0, h, h)), chart((9.8, h, h))], fill="#d1cdc2", width=1)
        for site, co in ((alt, "#9a9988"), (w, "#334844")):
            e, f = endpoints(site)
            d.line([chart(e), chart(f)], fill=co, width=9)
            for p in (e, f):
                x, y = chart(p)
                d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=co)
        for k, line in w["trial_lines"].items():
            a, b = map(chart, line)
            co = palette[k]
            d.line((a, b), fill=co, width=4)
            x, y = a
            d.text((x + 8, y - 8), k, font=normal, fill=co)
            for x, y in (a, b):
                d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=co)
    verdicts = evaluate(w)
    d.text(
        (32, 850),
        f"Base {verdicts['answer']}.  Dark finite axis is installed.  Muted axis is the alternate pairing.",
        font=normal,
        fill="#253c3f",
    )
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "world-review.png")
