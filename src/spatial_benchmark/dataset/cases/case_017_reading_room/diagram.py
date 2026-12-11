"""Draw the private alcove graph and pose geometry from the shared layout."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_017_reading_room.layout import (
    BASE,
    BODY_HALF,
    FLOOR_STUDS,
    ROOM_CENTERS,
    RUNNER_COLORS,
    RUNNER_HALF_WIDTH,
    RUNNER_Y,
    STRAP,
    TOY,
    XY,
    geometry,
)


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    if layout != geometry():
        raise ValueError("The reading-room diagram was supplied a different layout.")
    image = Image.new("RGB", (1200, 730), "#f6efe2")
    draw = ImageDraw.Draw(image)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    label = ImageFont.truetype("DejaVuSans.ttf", 17)
    ink = "#3d3731"

    def pixel(point: XY) -> XY:
        return 600 + 0.139 * point[0], 663 - 0.139 * point[1]

    def rectangle(x0: float, x1: float, y0: float, y1: float) -> tuple[XY, XY]:
        return pixel((x0, y1)), pixel((x1, y0))

    draw.text((32, 25), case.title, font=title, fill=ink)
    draw.text(
        (33, 64),
        "Private plan of the parked chest frames and concealed panels",
        font=label,
        fill=ink,
    )
    draw.rectangle(rectangle(-3630, 3630, 50, 3780), outline=ink, width=3)
    draw.rectangle(rectangle(-215, 215, 2090, 3650), fill="#d9c7b0")
    for lane, ((x, y), direction) in enumerate(
        zip(ROOM_CENTERS, BASE.directions, strict=True)
    ):
        w, d = BODY_HALF
        draw.rectangle(rectangle(x - w, x + w, y - d, y + d), outline=ink, width=4)
        draw.rectangle(
            rectangle(x - RUNNER_HALF_WIDTH, x + RUNNER_HALF_WIDTH, *RUNNER_Y),
            fill=RUNNER_COLORS[lane],
        )
        wording = "Selected runner" if lane == BASE.branch else "Alternate runner"
        draw.text(pixel((x - 500, 650)), wording, fill="#fff6e6", font=label)
        draw.rectangle(
            rectangle(
                x - 136, x + 136, y - direction * 418 - 15, y - direction * 418 + 15
            ),
            fill=STRAP,
        )
        draw.text(
            pixel((x - 520, 3520)), f"Reading alcove {lane + 1}", font=label, fill=ink
        )

    for panel in BASE.panels():
        draw.rectangle(rectangle(*panel.bounds), fill=panel.color)
        x, y = pixel(panel.center)
        draw.text((x - 7, y - 21), panel.name, font=title, fill=ink)
    for anchor, hue in FLOOR_STUDS:
        x, y = pixel(anchor)
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=hue)
    x, y = pixel(BASE.point())
    draw.ellipse((x - 10, y - 10, x + 10, y + 10), fill=TOY, outline=ink, width=2)
    draw.text((440, 682), "Entrance from the preparation room", font=label, fill=ink)
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "text-prototype.png")
