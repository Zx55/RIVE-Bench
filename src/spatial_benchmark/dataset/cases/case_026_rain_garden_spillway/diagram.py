"""Private ground projection and single-role controls."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.layout import (
    BASE,
    WORLDS,
    scene_layout,
)


def xy(x: float, y: float) -> tuple[float, float]:
    return 85 + x * 89, 730 - y * 89


def plan(case: CaseDefinition, layout: Record, output: Path) -> None:
    if layout != scene_layout():
        raise ValueError("Private spillway plan must use the frozen geometry.")
    canvas = Image.new("RGB", (1430, 815), "#f8f6ec")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 34)
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 23)
    small = ImageFont.truetype("DejaVuSans.ttf", 19)
    ink = "#3d443e"
    draw.text((70, 45), f"{case.title} · private plan", fill=ink, font=title)
    draw.text(
        (70, 103),
        "One pitch = 650 mm. Positive x follows orange. Positive y follows blue.",
        fill=ink,
        font=small,
    )
    for i in range(9):
        draw.line((xy(i, 0), xy(i, 6)), fill="#d2cbb9", width=2)
    for i in range(7):
        draw.line((xy(0, i), xy(8, i)), fill="#d2cbb9", width=2)

    draw.line((xy(0, 6), xy(8, 6)), fill="#3b7690", width=11)
    draw.line((xy(8, 0), xy(8, 6)), fill="#bf703b", width=8)
    for mouth in BASE.mouths:
        a, b = map(float, mouth.edges)
        draw.line((xy(a, 6), xy(b, 6)), fill="#24353e", width=11)
        draw.text(
            xy((a + b) / 2, 6.24), mouth.letter, fill=ink, font=heading, anchor="mm"
        )
    colors = ("#257051", "#be7850", "#906383", "#5392a2")
    notes = (
        "Both measured grades",
        "Reduce orange-axis grade",
        "Reduce blue-axis grade",
        "Move the start disk",
    )
    for i, (state, color, note) in enumerate(
        zip(list(WORLDS.values())[:4], colors, notes, strict=True)
    ):
        start = xy(*map(float, state.start))
        end = xy(float(state.encounter()), 6)
        draw.line((start, end), fill=color, width=4)
        for x, y in (start, end):
            draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=color)
        draw.text((860, 188 + 106 * i), note, fill=color, font=heading)
        draw.text(
            (860, 221 + 106 * i),
            f"First curb x = {float(state.encounter()):.3f}    Opening {state.answer()}",
            fill=ink,
            font=small,
        )

    x, y = map(float, BASE.start)
    draw.line((xy(x, y), xy(x, 6)), fill="#969b91", width=3)
    draw.text(
        (860, 626), "Swap the curb modules to change C to D.", fill=ink, font=small
    )
    draw.text(
        (860, 668),
        "Following only the higher grade also gives D.",
        fill=ink,
        font=small,
    )
    output.mkdir(parents=True, exist_ok=True)
    canvas.save(output / "text-prototype.png")
