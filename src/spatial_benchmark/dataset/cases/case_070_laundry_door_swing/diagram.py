"""Draw the exact private floor layout and outward sweep sectors."""

from math import cos, pi, radians, sin
from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import Record


def draw_plan(plan: Record, path: Path) -> None:
    image = Image.new("RGB", (1040, 940), "#f5eddf")
    canvas = ImageDraw.Draw(image)
    scale = 114

    def px(x: float, y: float) -> tuple[float, float]:
        return 524 + scale * x, 364 - scale * y

    def area(bounds: tuple[float, float, float, float], color: str) -> None:
        x0, y0, x1, y1 = bounds
        canvas.rectangle(
            (px(x0, y1), px(x1, y0)), fill=color, outline="#8c8273", width=2
        )

    area((-3.34, -4.20, 3.72, 0.0), "#ded0b7")
    area((-3.34, 0, -0.55, 2.56), "#b5c9be")
    area((-0.55, 0, 2.79, 2.56), "#cfccb5")
    for x0, x1 in ((-3.34, -1.68), (-0.72, 0.82), (1.78, 2.79)):
        area((x0, -0.02, x1, 0.17), "#817866")

    for door in plan["doors"].values():
        x, y = door["hinge"]
        left = radians(door["open_degrees"])
        right = pi / 2
        length = door["width"]
        sector = [
            px(x + length * cos(a), y - length * sin(a))
            for i in range(81)
            for a in (left + (right - left) * i / 80,)
        ]
        hinge = px(x, y)
        canvas.polygon([hinge, *sector], fill="#f1ce96", outline="#997740", width=2)
        canvas.line([hinge, sector[0]], fill="#584937", width=5)

    for name, obj in plan["furniture"].items():
        x, y = obj["axis"]
        radius = obj["radius"]
        canvas.ellipse(
            (px(x - radius, y + radius), px(x + radius, y - radius)),
            fill="#b88c67",
            outline="#6f5641",
            width=2,
        )
        u, v = px(x, y - radius)
        canvas.text((u - 27, v + 3), name.replace("_", " "), fill="#4b3c30")

    for name in ("laundry", "hall", "low_leaf", "side_entry"):
        cam = plan["cameras"][name]
        x, y, _ = cam["position"]
        u, v = px(x, y)
        canvas.ellipse((u - 4, v - 4, u + 4, v + 4), fill="#345d67")
        canvas.text((u + 7, v + 6), name.replace("_", " "), fill="#345d67")

    canvas.text(px(-3.10, 2.33), "Laundry room", fill="#294d42")
    canvas.text(px(-0.23, 2.33), "Utility sink room", fill="#4a4333")
    canvas.text(px(-3.10, -3.50), "Shared hall", fill="#4b3c30")
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
