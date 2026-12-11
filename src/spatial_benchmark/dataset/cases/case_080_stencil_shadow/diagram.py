"""Private text-stage map of the potential square coverage."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .layout import project


def draw(_case: CaseDefinition, plan: Record, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (1040, 620), "#e8e3d7")
    pen = ImageDraw.Draw(image)

    def px(x: float, y: float) -> tuple[int, int]:
        return round(560 + 489 * x), round(310 - 489 * y)

    state = plan["worlds"]["base"]
    for key, stroke in (("lit_socket_x", "#a78b69"), ("empty_socket_x", "#657f77")):
        center, r = project(state, plan[key])
        pen.ellipse((*px(center - r, r), *px(center + r, -r)), outline=stroke, width=6)
    r = plan["square_half_side"]
    for key, row in plan["samples"].items():
        x, y = row["center"]
        pen.rectangle((*px(x - r, y + r), *px(x + r, y - r)), fill="#" + row["color"])
        pen.text(px(x - 0.008, y + 0.008), key, fill="#312b26")
    pen.text((35, 34), "Point-light shadow on the sample floor", fill="#413a31")
    image.save(directory / "world-review.png")
