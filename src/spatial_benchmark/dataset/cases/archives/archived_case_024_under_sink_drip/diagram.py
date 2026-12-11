"""Draw the plate outline and catcher mouths in the common cabinet frame."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import Record


def draw_plan(layout: Record, path: Path) -> None:
    canvas = Image.new("RGB", (960, 770), "#f3eee3")
    pen = ImageDraw.Draw(canvas)
    scale = 802

    def px(x: float, y: float) -> tuple[float, float]:
        return 480 + x * scale, 390 - y * scale

    for name, tub in layout["tubs"].items():
        x, y = tub["center"]
        w, h = tub["opening"]
        pen.rectangle(
            (px(x - w / 2, y + h / 2), px(x + w / 2, y - h / 2)),
            fill="#" + tub["color"],
            outline="#364a40",
            width=3,
        )
        xo, yo = px(x, y)
        pen.text((xo - 19, yo + 15), name, fill="white")

    frame = layout["plate"]
    x0, x1 = frame["x"]
    y0, y1 = frame["y"]
    pen.rectangle((px(x0, y1), px(x1, y0)), outline="#364a40", width=5)
    gx, gy = frame["grade"]
    run = min(max(abs(x0), x1) / abs(gx), max(abs(y0), y1) / abs(gy))
    stop = px(-gx * run, -gy * run)
    pen.line((px(0, 0), stop), fill="#273e2d", width=6)
    pen.ellipse((stop[0] - 6, stop[1] - 6, stop[0] + 6, stop[1] + 6), fill="#273e2d")
    pen.text(
        (48, 44), "Private plan of the drip plate and four tub openings", fill="#364a40"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)
