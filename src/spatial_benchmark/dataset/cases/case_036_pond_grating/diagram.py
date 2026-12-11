"""Draw the private optical and aperture authoring diagrams from the layout."""

from fractions import Fraction
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

INK = "#1c353c"
WATER = "#cae4e8"
RAY = "#14768b"
WRONG = "#9b502f"
WALL = "#6e827e"
PAPER = "#f5f2e8"


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    image = Image.new("RGB", (1360, 880), PAPER)
    draw = ImageDraw.Draw(image)
    world = layout["worlds"]["base"]

    def text(x: int, y: int, value: str, size: int = 24, color: str = INK) -> None:
        draw.text((x, y), value, color, font=ImageFont.load_default(size=size))

    def point(x: float, z: float) -> tuple[int, int]:
        return round(175 + 194 * x), round(282 - 130 * z)

    c = Fraction(layout["cos_air"])
    t = Fraction(layout["water_slope"])
    depth = world["depth_mm"] / 1000
    entry = float(Fraction(world["water_entry_x_m"]))
    target = world["disk_x_tenth_mm"] / 10_000
    straight = entry + depth * float(Fraction(4, 3))

    text(50, 33, case.title, 40)
    text(
        50,
        93,
        "Private authoring diagram · longitudinal section and released-view roles",
    )
    draw.rectangle((75, 282, 1245, point(0, -depth)[1]), fill=WATER)
    draw.line((75, 282, 1245, 282), RAY, 4)
    draw.line((75, point(0, -depth)[1], 1245, point(0, -depth)[1]), WALL, 4)
    draw.line(
        [point(entry - 1.45, 1.0875), point(entry, 0), point(target, -depth)], RAY, 6
    )
    draw.line([point(entry, 0), point(straight, -depth)], WRONG, 3)
    px, py = point(target, -depth)
    draw.ellipse((px - 11, py - 11, px + 11, py + 11), "#e5a53b", INK, 2)
    text(80, 244, "Flat water surface")
    text(925, 310, "Orange End")
    draw.line(((1060, 324), (1115, 324)), INK, 3)
    draw.polygon(((1115, 324), (1104, 317), (1104, 331)), INK)
    text(450, 160, f"Parallel viewer: cos(air angle) = {c}")
    text(250, 442, f"Depth {depth:.2f} m · tan(water angle) = {t}")
    text(px - 80, py + 20, f"Disk {target:.2f} m")
    text(990, py - 30, "Straight extension", color=WRONG)

    text(60, 620, "Four distinct source roles", 31)
    for i, caption in enumerate(
        (
            "1  Wet viewer · apparent disk and square",
            "2  Depth staff · surface to floor",
            "3  Stop rail · signed grating displacement",
            "4  Screened top plan · parked hatch extents",
        )
    ):
        text(65 + 660 * (i % 2), 681 + 49 * (i // 2), caption)
    text(
        65,
        816,
        "Author-side coordinates and this diagram are withheld from the released item.",
    )
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "text-prototype.png")
