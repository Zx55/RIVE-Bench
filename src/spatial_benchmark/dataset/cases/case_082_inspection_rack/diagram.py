"""Private text-stage cross section through the physical sight guide."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record


def draw(_case: CaseDefinition, plan: Record, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (1040, 800), "#ebe6da")
    editor = ImageDraw.Draw(image)

    def pt(x: float, y: float) -> tuple[int, int]:
        return round(530 + 408 * x), round(584 - 318 * y)

    for slot_y, name in zip(
        plan["rail_y"], plan["worlds"]["base"]["order"], strict=True
    ):
        left, right, *z = plan["screens"][name]["outer"]
        gaps = plan["screens"][name]["slots"]
        boundaries = [left, *(v for rng in gaps for v in rng), right]
        for a, b in zip(boundaries[::2], boundaries[1::2], strict=True):
            editor.line(
                (*pt(a, slot_y), *pt(b, slot_y)),
                fill="#" + plan["screens"][name]["color"],
                width=9,
            )
    e = pt(*plan["eye"])
    tail = pt(plan["dots"]["B"]["x"], plan["back_y"])
    editor.line((*e, *tail), fill="#aa8a52", width=4)
    for row in plan["dots"].values():
        a, b = pt(row["x"], plan["back_y"])
        editor.ellipse((a - 9, b - 9, a + 9, b + 9), fill="#" + row["color"])
    editor.text(
        (37, 36), "Finite sightline from the brass viewing ring", fill="#4d463a"
    )
    image.save(directory / "world-review.png")
