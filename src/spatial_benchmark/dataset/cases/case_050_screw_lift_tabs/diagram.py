"""Draw the metric angular-height development used for scene review."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import angle_as_turned, height_per_degree


def draw(_case: CaseDefinition, layout: Record, root: Path) -> None:
    world = layout["worlds"]["base"]
    image = Image.new("RGB", (1250, 670), "#eee8d9")
    pen = ImageDraw.Draw(image)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    label = ImageFont.truetype("DejaVuSans.ttf", 17)
    ink = "#343c37"
    pen.text(
        (52, 29), "Screw-lift tabs · private angular development", fill=ink, font=title
    )
    pen.text(
        (54, 85),
        "Tab heights relative to the parked roller center",
        fill=ink,
        font=label,
    )

    def chart(angle: float, height_m: float) -> tuple[float, float]:
        return 524 + 3.12 * angle, 560 - 3000 * height_m

    for z in range(0, 141, 20):
        a, b = chart(-143, z / 1000), chart(190, z / 1000)
        pen.line((a, b), fill="#c7c7b6", width=1)
        pen.text((a[0] - 42, a[1] - 8), str(z), fill=ink, font=label)
    for t in (-120, -90, -60, -30, 0, 30, 60, 90, 120, 150, 180):
        a, b = chart(t, 0), chart(t, 0.14)
        pen.line((a, b), fill="#c7c7b6", width=1)
        pen.text((a[0] - 14, a[1] + 17), f"{t}°", fill=ink, font=label)
    palettes = {"A": "#b87f67", "B": "#719388", "C": "#738bae", "D": "#a485ae"}
    for key, tab in world["tabs"].items():
        t = angle_as_turned(world, tab)
        half = tab["halfspan_deg"]
        low, high = tab["height"]
        pen.rectangle(
            (*chart(t - half, high), *chart(t + half, low)),
            fill=palettes[key],
            outline=ink,
            width=2,
        )
        pen.text(chart(t, (low + high) / 2), key, fill=ink, font=label, anchor="mm")
    a, b = chart(0, 0), chart(180, 180 * height_per_degree(world))
    pen.line((a, b), fill="#255a49", width=4)
    pen.text(
        (52, 618),
        "Signed angular coordinates along the fixed collar",
        fill=ink,
        font=label,
    )
    root.mkdir(exist_ok=True, parents=True)
    image.save(root / "world-review.png")
