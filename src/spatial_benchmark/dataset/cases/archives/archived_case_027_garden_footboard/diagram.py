"""Private view of the continuous walkable surfaces and board positions."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import Record


def plan_image(layout: Record, path: Path) -> None:
    picture = Image.new("RGB", (1140, 890), "#f4eee0")
    pen = ImageDraw.Draw(picture)

    def pos(x: float, y: float) -> tuple[float, float]:
        return 568 + x * 79, 426 - y * 79

    def box(bounds: list[float], fill: str, edge: str = "#867e6b") -> None:
        x0, x1, y0, y1 = bounds
        pen.rectangle((pos(x0, y1), pos(x1, y0)), fill=fill, outline=edge, width=3)

    box([-6.4, 5.9, -4.15, 4.15], "#c4c2a4")
    box([-0.41, 0.41, -4.13, 4.13], "#919a88")
    for name, bounds in layout["paths"].items():
        box(bounds, "#e4d7bc" if name.startswith("west") else "#e9ded0")
    box(layout["shed"], "#a5876a")
    for name, board in layout["boards"].items():
        x, y = board["center"]
        half_length = board["length"] / 2
        half_width = board["width"] / 2
        if board["heading"] == 90:
            half_length, half_width = half_width, half_length
        box(
            [x - half_length, x + half_length, y - half_width, y + half_width],
            "#af8860",
            "#765840",
        )
        u, v = pos(x, y)
        pen.text((u - 30, v - 23), name, fill="#604c38")
    for name, coords in layout["destination_centers"].items():
        u, v = pos(*coords)
        pen.text((u - 22, v + 14), name.replace("_", " "), fill="#4f4639")
    pen.line((pos(0.90, -0.36), pos(1.39, -0.36)), fill="#934c45", width=4)
    pen.text((630, 433), "undressed break", fill="#934c45")
    pen.text((45, 24), "Private circulation plan", fill="#504b3d")
    path.parent.mkdir(parents=True, exist_ok=True)
    picture.save(path)
