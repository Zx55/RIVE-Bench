"""Draw the private text-stage floor plan from the staged fixture."""

from fractions import Fraction
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .verification.metrics import world_values


def draw(_case: CaseDefinition, fixture: Record, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    panel = Image.new("RGB", (1080, 900), "#f4f1e7")
    canvas = ImageDraw.Draw(panel)
    font = ImageFont.truetype("DejaVuSans.ttf", 20)
    title_font = ImageFont.truetype("DejaVuSans-Bold.ttf", 32)

    def at(x: float, y: float) -> tuple[float, float]:
        return 540 + 173 * x, 449 - 173 * y

    def mark(x: float, y: float, radius: float, color: str) -> None:
        u, v = at(x, y)
        canvas.ellipse((u - radius, v - radius, u + radius, v + radius), fill=color)

    canvas.text(
        (31, 27),
        "Arc-layout trolley · private floor plan",
        font=title_font,
        fill="#293238",
    )
    jx, jy = fixture["floor_anchor_offset"]
    for i in range(-4, 5):
        x = jx + fixture["floor_joint_pitch"] * i
        y = jy + fixture["floor_joint_pitch"] * i
        canvas.line([at(x, -2.18), at(x, 2.02)], fill="#d8d4ca")
        canvas.line([at(-2.43, y), at(2.43, y)], fill="#d8d4ca")

    west, east, south, north = fixture["deck_bounds"]
    canvas.rectangle(
        [at(west, north), at(east, south)], fill="#e9d8b9", outline="#5c6663", width=3
    )
    canvas.line([at(0, north), at(0, south)], fill="#7d8b8c", width=5)
    yy = fixture["strip_y"]
    canvas.line([at(-2.42, yy), at(2.42, yy)], fill="#477b60", width=10)
    canvas.text(at(-1.0, yy - 0.10), "Green floor strip", font=font, fill="#477b60")

    world = fixture["worlds"]["base"]
    wx, wy = (
        float(Fraction(value)) / 1000
        for value in world_values(fixture, "base")["center_mm"]
    )
    for wheel, color in zip(world["wheels"], ("#33828c", "#ad642d"), strict=True):
        x, y = wheel["center"]
        canvas.line(
            [at(x - 0.30, y - 0.30 * wheel["slope"]), at(wx, wy)], fill=color, width=4
        )
        mark(x, y, 8, color)

    for x, y in fixture["ball_supports"]:
        mark(x, y, 7, "#69787b")

    mx, my = fixture["handle"]
    canvas.line([at(mx, my - 0.12), at(mx, my + 0.12)], fill="#c69939", width=10)
    mark(wx, wy, 9, "#293238")
    canvas.text(at(wx + 0.08, wy + 0.11), "Turn center", font=font, fill="#293238")

    for letter, pairs in world["pairs"].items():
        px, py = pairs["pin"]
        qx, qy = pairs["disc"]
        canvas.line([at(px, py), at(qx, qy)], fill="#8b786c", width=2)
        mark(px, py, 7, "#8b786c")
        mark(qx, qy, 15, "#756459")
        canvas.text(at(qx, qy), letter, font=font, fill="white", anchor="mm")

    panel.save(output / "world-review.png")
