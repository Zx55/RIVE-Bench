"""Private floor plan and side section for the gravity guide."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_034_gravity_test_stand.layout import (
    FRAME,
    deck_z,
    disposition,
)

Point2 = tuple[float, float]
TEAL = (43, 106, 109)
CUP_COLOR = (133, 148, 154)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(name, size)


def draw_plan(case: CaseDefinition, layout: Record, output: Path) -> None:
    image = Image.new("RGB", (1600, 830), (244, 243, 235))
    draw = ImageDraw.Draw(image)
    ink = (34, 49, 45)
    muted = (88, 104, 99)
    drop_color = (176, 74, 50)
    route_color = (184, 133, 38)

    def label(
        x: float, y: float, value: str, size: int = 19, bold: bool = False
    ) -> None:
        draw.text((x, y), value, fill=ink, font=font(size, bold))

    def plan(x: float, y: float) -> Point2:
        return 382 + 245 * x, 405 - 245 * y

    def section(x: float, z: float) -> Point2:
        return 1191 + 206 * x, 701 - 206 * z

    def outline(
        points: list[Point2], color: tuple[int, int, int], width: int = 3
    ) -> None:
        draw.line(points, fill=color, width=width, joint="curve")

    def rect(
        p0: Point2, p1: Point2, fill: tuple[int, int, int], edge: tuple[int, int, int]
    ) -> None:
        draw.rectangle(
            (
                min(p0[0], p1[0]),
                min(p0[1], p1[1]),
                max(p0[0], p1[0]),
                max(p0[1], p1[1]),
            ),
            fill=fill,
            outline=edge,
            width=3,
        )

    def arrow(start: Point2, end: Point2, color: tuple[int, int, int]) -> None:
        outline([start, end], color, 6)
        delta = (end[0] - start[0], end[1] - start[1])
        length = (delta[0] ** 2 + delta[1] ** 2) ** 0.5
        x, y = delta[0] / length, delta[1] / length
        a = (end[0] - 17 * x + 7 * y, end[1] - 17 * y - 7 * x)
        b = (end[0] - 17 * x - 7 * y, end[1] - 17 * y + 7 * x)
        draw.polygon((end, a, b), fill=color)

    label(42, 35, case.title, 35, True)
    label(42, 90, "Private plan and side section through the far lane", 22)
    label(45, 148, "Later pose from above", 24, True)
    label(841, 148, "Far lane and its two receivers", 24, True)

    rect(plan(-1.22, -0.82), plan(1.22, 0.82), (230, 231, 220), muted)
    rect(plan(-0.83, -0.62), plan(0.83, 0.62), (195, 207, 199), TEAL)
    for side, name in ((-1, "left"), (1, "right")):
        x = side * 0.89
        for row, y in (("near", -0.315), ("far", 0.315)):
            letter = layout["base_cup_labels"][row + "_" + name]
            rect(plan(x - 0.18, y - 0.18), plan(x + 0.18, y + 0.18), CUP_COLOR, ink)
            tip_x, tip_y = plan(x, y)
            draw.ellipse((tip_x - 8, tip_y - 8, tip_x + 8, tip_y + 8), fill=ink)
            label(tip_x - 8, tip_y + 13, letter, 23, True)

    feeder_half = FRAME["feeder_half_width"]
    corners = [
        plan(-feeder_half, -feeder_half),
        plan(feeder_half, -feeder_half),
        plan(feeder_half, feeder_half),
        plan(-feeder_half, feeder_half),
    ]
    outline(corners + corners[:1], muted)
    outline([plan(-0.48, 0.73), plan(0.48, 0.73)], route_color, 9)
    outline([plan(-0.83, 0), plan(0.83, 0)], TEAL, 7)
    drop = tuple(disposition(layout["nominal"])["drop_xy_m"])
    x, y = plan(*drop)
    draw.ellipse((x - 12, y - 12, x + 12, y + 12), fill=drop_color)
    arrow(plan(drop[0] + 0.065, drop[1]), plan(0.76, drop[1]), route_color)
    label(87, 604, "Teal end", 20)
    label(603, 604, "Ochre end", 20)
    label(134, 637, "Inspection side", 20)
    arrow((324, 648), (326, 611), muted)
    label(82, 707, "Red dot marks the hidden drop. Yellow marks the keyed handle", 18)
    label(82, 735, "and the nominal downhill route. Dark dots mark the fixed tips.", 18)

    rect(section(-1.18, 0.10), section(1.18, 0.17), (128, 144, 139), muted)
    for side, name in ((-1, "left"), (1, "right")):
        x = side * 0.89
        letter = layout["base_cup_labels"]["far_" + name]
        rect(section(x - 0.235, 0.174), section(x + 0.235, 0.36), CUP_COLOR, ink)
        outlet_in, outlet_out = sorted((side * 0.780, side * 1.107))
        chute = [
            section(outlet_in, 1.203),
            section(outlet_out, 1.203),
            section(x + 0.089, 0.793),
            section(x - 0.089, 0.793),
        ]
        draw.polygon(chute, fill=(169, 179, 176), outline=muted, width=3)
        rect(
            section(x - 0.080, 0.605), section(x + 0.080, 0.793), (133, 147, 145), muted
        )
        cup_x, cup_y = section(x, 0.26)
        label(cup_x - 8, cup_y - 16, letter, 24, True)
    outline(
        [section(-0.83, deck_z(-0.83, 1)), section(0.83, deck_z(0.83, 1))], TEAL, 10
    )
    for index in range(15):
        x0 = -0.83 + 1.66 * index / 15
        x1 = x0 + 0.055
        outline([section(x0, deck_z(x0, -1)), section(x1, deck_z(x1, -1))], muted, 2)
    rect(section(-0.63, 2.04), section(0.63, 2.34), (125, 139, 134), muted)
    outline([section(-0.76, 2.04), section(0.76, 2.04)], (70, 87, 79), 5)
    arrow(
        section(drop[0], 2.01), section(drop[0], deck_z(drop[0], 1) + 0.035), drop_color
    )
    arrow(
        section(drop[0] + 0.04, deck_z(drop[0] + 0.04, 1) + 0.041),
        section(0.72, deck_z(0.72, 1) + 0.041),
        route_color,
    )
    arrow(section(0.89, 0.564), section(0.89, 0.391), route_color)
    label(848, 707, "The lower lip discharges to its own fixed chute.", 18)
    label(848, 735, "The dashed deck is the reverse-incline control.", 18)

    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "text-prototype.png")
