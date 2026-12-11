"""Draw the private metric plan from the case's checked geometry."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_038_patio_cord.layout import (
    HEIGHTS,
    OPTIONS,
    POST,
    STAKE_FOOTS,
    STATES,
    geometry,
    project,
)


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    if layout != geometry():
        raise ValueError("Private cord plan must use native scene geometry.")
    image = Image.new("RGB", (1190, 780), "#f4f0e8")
    draw = ImageDraw.Draw(image)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    caption = ImageFont.truetype("DejaVuSans.ttf", 19)
    draw.text((38, 31), case.title, fill="#303735", font=title)
    draw.text(
        (39, 75),
        "Private ground projection and directional cast",
        fill="#303735",
        font=caption,
    )

    def xy(x: float, y: float) -> tuple[float, float]:
        return 63 + 49 * x, 455 - 49 * y

    for x in range(12):
        draw.line([xy(x, -6), xy(x, 7)], fill="#d8d1c5")
    for y in range(-6, 8):
        draw.line([xy(0, y), xy(11, y)], fill="#d8d1c5")
    state = STATES["base"]
    for letter, (x, y) in zip(OPTIONS, state.marks, strict=True):
        draw.rectangle([xy(x, y + 1), xy(x + 1, y)], fill="#a9c9bc", outline="#789b8d")
        draw.text(
            xy(x + 0.5, y + 0.5), letter, fill="#2e564c", font=caption, anchor="mm"
        )
    first = project(state.low, HEIGHTS[1], state.shift)
    second = project(state.high, HEIGHTS[2], state.shift)
    draw.line([xy(*state.low), xy(*state.high)], fill="#bb4d24", width=6)
    draw.line([xy(*first), xy(*second)], fill="#393f45", width=5)
    for endpoint, shadow, foot in zip(
        (state.low, state.high), (first, second), STAKE_FOOTS, strict=True
    ):
        draw.line([xy(*endpoint), xy(*shadow)], fill="#938377", width=2)
        draw.line([xy(*shadow), xy(*foot)], fill="#a5a099", width=2)
    draw.line(
        [xy(*POST), xy(*project(POST, HEIGHTS[0], state.shift))],
        fill="#427c95",
        width=5,
    )
    descriptions = (
        ("Image 1", "The upright blue post calibrates the two light components."),
        ("Image 2", "Unequal-height tag shadows specify the hidden segment."),
        ("Image 3", "The cleared patio supplies the independent tile positions."),
        ("Answer C", "The red ground projection crosses the interior of C."),
    )
    for index, (header, line) in enumerate(descriptions):
        y = 172 + index * 120
        draw.text((640, y), header, fill="#303735", font=title)
        draw.text((640, y + 41), line, fill="#555c55", font=caption)
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "text-prototype.png")
