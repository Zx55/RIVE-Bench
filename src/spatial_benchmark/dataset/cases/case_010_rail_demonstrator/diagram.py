"""Draw the private camera-role and control layouts from the motion model."""

from __future__ import annotations


from PIL import Image, ImageDraw, ImageFont

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.motion import (
    BASE,
    COUNTERPART,
    LOCATORS,
    STOPS,
    Point,
    World,
    routes,
    verdict,
)

FONT = "DejaVuSans.ttf"
FONT_BOLD = "DejaVuSans-Bold.ttf"


def plan_panel(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    world: World,
    title: str,
) -> None:
    color = (29, 46, 54)
    bold = ImageFont.truetype(FONT_BOLD, 24)
    small = ImageFont.truetype(FONT, 17)

    def pixel(point: Point) -> tuple[float, float]:
        return x0 + 74 + (point[0] + 770) * 0.19, y0 + 324 - (point[1] + 900) * 0.165

    def circle(point: Point, radius: int, fill: str | None, outline: str) -> None:
        x, y = pixel(point)
        draw.ellipse(
            (x - radius, y - radius, x + radius, y + radius),
            fill=fill,
            outline=outline,
            width=2,
        )

    draw.text((x0 + 10, y0 - 12), title, fill=color, font=bold)
    for bounds in routes(world.connector).values():
        draw.line([pixel(p) for p in bounds], width=3, fill="#6d685f")
    for number, p in enumerate(STOPS):
        circle(p, 10, "#f9e7c2", "#8b6030")
        u, v = pixel(p)
        draw.text((u + 13, v + 2), str(number), font=small, fill=color)
    for p in LOCATORS:
        circle(p, 6, "#448288", "#37757b")
    for label, p in zip("ABCD", world.pads, strict=True):
        circle(p, 10, "#ca7f41", "#843d22")
        u, v = pixel(p)
        draw.text((u - 8, v + 16), label, font=small, fill=color)
    x, y = pixel(STOPS[world.occupancies[-1][0]])
    radius_x, radius_y = world.arm_radius * 0.19, world.arm_radius * 0.165
    draw.ellipse(
        (x - radius_x, y - radius_y, x + radius_x, y + radius_y),
        outline="#1a8468",
        width=3,
    )
    sequence = "   ".join(f"{a}|{b}" for a, b in world.occupancies)
    draw.text(
        (x0 + 10, y0 + 366),
        f"Target | other at each tick      {sequence}      Pad result {verdict(world)['answer']}",
        font=small,
        fill=color,
    )


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    canvas = Image.new("RGB", (1100, 940), "#f6f2e8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(FONT_BOLD, 33)
    draw.text((40, 24), case.title, font=title, fill="#21333d")
    draw.text(
        (40, 69),
        "Private plan of the guide routes, ordered stops and arm reach.",
        font=ImageFont.truetype(FONT, 20),
        fill="#334854",
    )
    plan_panel(draw, 38, 120, BASE, "Base guide with two through connections")
    plan_panel(
        draw, 38, 525, COUNTERPART, "Private completion with two return connections"
    )
    output.mkdir(parents=True, exist_ok=True)
    canvas.save(output / "text-prototype.png")
