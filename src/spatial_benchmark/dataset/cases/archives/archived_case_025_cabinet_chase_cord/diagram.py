"""Draw the private common plan and the cleared cabinet centerline."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import Record


def plan_image(plan: Record, path: Path) -> None:
    image = Image.new("RGB", (1040, 790), "#f5efe4")
    draw = ImageDraw.Draw(image)
    scale = 224

    def xy(x: float, y: float) -> tuple[float, float]:
        return 274 + x * scale, 434 - y * scale

    def region(bounds: tuple[float, float, float, float], tint: str) -> None:
        x0, y0, x1, y1 = bounds
        draw.rectangle((xy(x0, y1), xy(x1, y0)), fill=tint, outline="#786e60", width=3)

    total = plan["outer_span"]
    front, rear = (plan["true_recesses"][k] for k in ("front", "rear"))
    near, far = (plan["decoy_recesses"][k] for k in ("front", "rear"))
    region((-1.01, -1.32, total + 1.0, 1.94), "#e1d5c0")
    region((0, -0.76, total, 1.94), "#a79680")
    region((0, -0.49, front, 0.49), "#b4c4ac")
    region((total - rear, -0.49, total, 0.49), "#b9c6ac")
    region((front, -0.235, total - rear, 0.235), "#d2c3a7")
    region((0, 0.96, near, 1.94), "#c3a085")
    region((total - far, 0.96, total, 1.94), "#c3a085")
    draw.line((xy(front, 0), xy(total - rear, 0)), fill="#5b463a", width=5)
    for x in (front, total - rear):
        u, v = xy(x, 0)
        draw.ellipse((u - 7, v - 7, u + 7, v + 7), fill="#ae773a")
    draw.text(xy(-0.92, -0.94), "Cleaning room", fill="#554a3c")
    draw.text(xy(0.63, -1.13), "Shared side hall", fill="#554a3c")
    draw.text(xy(total + 0.12, -0.94), "Linen room", fill="#554a3c")
    draw.text(
        (63, 26),
        "Private plan of the opposed recesses and line between the centered eyes",
        fill="#554a3c",
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
