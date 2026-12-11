"""Top view of recorded points and possible final wall hooks."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .layout import peg


def draw(_case: CaseDefinition, plan: Record, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (1024, 680), "#eee9dc")
    canvas = ImageDraw.Draw(im)

    def point(x: float, y: float) -> tuple[int, int]:
        return round(512 + 342 * x), round(72 - 342 * y)

    canvas.line((*point(-1.25, 0), *point(1.25, 0)), fill="#7e7060", width=7)
    for letter, row in plan["hooks"].items():
        x, y = point(row["x"], plan["hook_yz"][0])
        canvas.ellipse((x - 10, y - 10, x + 10, y + 10), fill="#a3844d")
        canvas.text((x - 5, y - 30), letter, fill="#3a3931")
    for name, color in (
        ("before", "#ad634c"),
        ("after", "#bc7257"),
        ("park", "#477988"),
    ):
        p = peg("base", name)
        x, y = point(p[0], p[1])
        canvas.ellipse((x - 11, y - 11, x + 11, y + 11), fill=color)
        canvas.text((x + 15, y), name, fill="#3a3931")
    pivot = point(*plan["pivot_xy"])
    canvas.ellipse(
        (pivot[0] - 13, pivot[1] - 13, pivot[0] + 13, pivot[1] + 13), fill="#756958"
    )
    im.save(directory / "world-review.png")
