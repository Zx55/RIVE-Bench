"""Draw the author-only pipe and elevation charts from the scene JSON."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_022_rainwater_court.layout import (
    PALETTE,
    STAGES,
)


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    image = Image.new("RGB", (1580, 960), "#f5f0e6")
    draw = ImageDraw.Draw(image)
    world = layout["worlds"]["base"]

    def title(x: int, y: int, value: str, size: int = 22) -> None:
        draw.text((x, y), value, "#203532", font=ImageFont.load_default(size=size))

    title(45, 35, case.title, 42)
    title(45, 100, "Authoring plan · three independently photographed pipe banks")
    ends = [STAGES[0][0], *(outgoing for _, outgoing in STAGES)]
    columns = (150, 545, 950, 1345)
    rows = (210, 355)
    for channel, route_color in enumerate(("#354c7d", "#a7672d")):
        for i, swap in enumerate(world["swaps"]):
            next_channel = channel ^ swap
            draw.line(
                (columns[i], rows[channel], columns[i + 1], rows[next_channel]),
                fill=route_color,
                width=7,
            )
            channel = next_channel
    for x, labels in zip(columns, ends, strict=True):
        for y, label in zip(rows, labels, strict=True):
            draw.ellipse(
                (x - 21, y - 21, x + 21, y + 21),
                fill="#" + PALETTE[label],
                outline="#293f3b",
                width=2,
            )
            title(x - 24, y + 30, label.title())

    draw.line((45, 460, 1535, 460), fill="#a59886", width=2)
    title(45, 489, f"Vertical chart · common sill offset {world['datum_delta_mm']} mm")
    for receiver, name, letters, x in (
        (1, "Arbor", "AD", 175),
        (0, "Potting", "BC", 850),
    ):
        title(x, 550, name, 28)
        floor = 875
        water = world["receivers_mm"][receiver]
        level = round(floor - 0.096 * water)
        draw.rectangle((x, 590, x + 545, floor), fill="#c6d4ce", outline="#61706b")
        draw.rectangle((x + 1, level, x + 544, floor - 1), fill="#80c3c3")
        title(x + 18, level + 13, f"Settled water {water} mm", 20)
        for i, letter in enumerate(letters):
            rim = world["mouth_tops_mm"]["ABCD".index(letter)]
            px, py = x + 275 + i * 150, round(floor - 0.096 * rim)
            draw.ellipse(
                (px - 20, py, px + 20, py + 40),
                fill="#243e48",
                outline="#a17c48",
                width=5,
            )
            title(px - 42, py - 27, f"{letter} · {rim} mm", 18)
    title(
        45,
        914,
        "Pipe crossings are separated in depth. Withhold these charts from solvers.",
    )
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "text-prototype.png")
