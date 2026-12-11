"""Draw the private part layout and signed arm swing from the frozen case."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_024_print_jig.layout import (
    ANCHORS,
    BASE,
    FACE_RADIUS,
    INPUT_X,
    MODULE,
    geometry,
)


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    if layout != geometry():
        raise ValueError("Private diagram must use the frozen jig.")
    output.mkdir(parents=True, exist_ok=True)
    chart = Image.new("RGB", (1230, 810), (239, 231, 217))
    draw = ImageDraw.Draw(chart)
    font = ImageFont.truetype("DejaVuSans.ttf", 23)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 34)
    dark = (43, 48, 43)
    colors = [(128, 148, 92), (186, 96, 83), (83, 133, 160), (192, 160, 91)]

    def pt(x: float, y: float) -> tuple[int, int]:
        return round(408 + x * 0.67), round(417 - y * 0.67)

    def disk(x: float, y: float, r: float, color: tuple[int, int, int]) -> None:
        draw.ellipse((*pt(x - r, y + r), *pt(x + r, y - r)), fill=color, outline=dark)

    draw.text((35, 27), case.title, fill=dark, font=title)
    draw.text(
        (35, 76),
        "Private top view · gear layer is below the proof plate",
        fill=dark,
        font=font,
    )
    draw.rounded_rectangle(
        (*pt(-445, 419), *pt(447, -419)), radius=11, fill=(183, 170, 149), outline=dark
    )
    for pad, shade in zip(BASE.pads, colors, strict=True):
        left, right, low, high = pad.edges()
        draw.rectangle((*pt(left, high), *pt(right, low)), fill=shade, outline=dark)
        draw.text(
            pt(pad.center[0], pad.center[1] + 45),
            pad.label,
            fill=dark,
            font=font,
            anchor="mm",
        )
    for x, y in ANCHORS:
        disk(x, y, 17, (191, 149, 71))

    for x, teeth in zip(BASE.gear_centers(), BASE.teeth, strict=True):
        r = MODULE * teeth / 2
        draw.ellipse((*pt(x - r, r), *pt(x + r, -r)), outline=(76, 86, 112), width=2)
        disk(x, 0, 6, dark)
    start = tuple(map(float, BASE.initial_tip()))
    end = tuple(map(float, BASE.final_tip()))
    draw.line((pt(0, 0), pt(*start)), fill=(98, 84, 73), width=8)
    draw.line((pt(0, 0), pt(*end)), fill=dark, width=8)
    disk(*start, FACE_RADIUS, (156, 103, 77))
    disk(*end, FACE_RADIUS, (60, 65, 52))
    r = abs(complex(*start))
    draw.arc((*pt(-r, r), *pt(r, -r)), -52, 40, fill=dark, width=3)
    draw.text(pt(INPUT_X + 5, 160), "input", fill=dark, font=font, anchor="mm")
    chart.save(output / "top-view.png")
