"""Draw the private starting dials and relative closure intervals."""

from math import cos, radians, sin
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from .geometry import World, evaluate


def draw_text(_case: Any, config: World, output: Path) -> None:
    world = config["worlds"]["base"]
    audit = evaluate(world)
    img = Image.new("RGB", (1260, 900), "#e9e5d9")
    draw = ImageDraw.Draw(img)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 32)
    body = ImageFont.truetype("DejaVuSans.ttf", 22)
    draw.text(
        (32, 32),
        "Beacon phase exhibit | Private metric plan",
        font=title,
        fill="#263b39",
    )
    draw.text(
        (32, 87),
        f"One clockwise stroke, {audit['stroke']}°. The red shaft turns counterclockwise.",
        font=body,
        fill="#263b39",
    )

    for i, (k, row) in enumerate(world["dials"].items()):
        x, y = (324 + 614 * (i % 2), 282 + 327 * (i // 2))
        draw.ellipse(
            (x - 115, y - 115, x + 115, y + 115),
            fill="#707e79",
            outline="#445251",
            width=3,
        )
        for a in range(0, 360, 15):
            u, v = sin(radians(a)), -cos(radians(a))
            draw.line(
                [(x + u * 102, y + v * 102), (x + u * 112, y + v * 112)],
                fill="#ede9db",
                width=2,
            )
        for degrees, length, color in (
            (row["red_deg"], 96, "#c44b34"),
            (row["cream_deg"], 86, "#f9e9b7"),
        ):
            u, v = sin(radians(degrees)), -cos(radians(degrees))
            draw.line([(x, y), (x + u * length, y + v * length)], fill=color, width=11)
        draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill="#3d4c48")
        verdict = audit["options"][k]
        mark = f"{k}   next alignment {verdict['first_alignment_crank_angle_deg']}° of crank"
        draw.text((x - 247, y + 135), mark, font=body, fill="#263b39")
        sense = "open 1:1" if row["cream_rate"] > 0 else "crossed 2:1"
        draw.text(
            (x - 247, y + 166),
            f"{sense}   {'aligns' if verdict['aligns'] else 'passes the stop'}",
            font=body,
            fill="#263b39",
        )

    output.mkdir(parents=True, exist_ok=True)
    img.save(output / "world-review.png")
