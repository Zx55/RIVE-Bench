"""Draw the private entryway specification from the authored layout."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.cases.case_018_entryway_mirror import case, layout as w
from spatial_benchmark.dataset.layouts.indoor import Box


def draw_prototype(output: Path) -> None:
    canvas = Image.new("RGB", (1260, 780), "#faf9f5")
    draw = ImageDraw.Draw(canvas)
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    body = ImageFont.truetype("DejaVuSans.ttf", 18)
    small = ImageFont.truetype("DejaVuSans.ttf", 15)

    def pixel(x: float, y: float) -> tuple[float, float]:
        return 343 + 84 * x, 504 - 84 * y

    def line(points: list[tuple[float, float]], color: str, width: int = 3) -> None:
        draw.line([pixel(*point) for point in points], fill=color, width=width)

    def footprint(box: Box, fill: str, outline: str) -> None:
        (left, bottom), (right, top) = box.footprint
        draw.rectangle(
            (*pixel(left, top), *pixel(right, bottom)), fill=fill, outline=outline
        )

    def mark(
        point: tuple[float, float], color: str, label: str, offset: tuple[int, int]
    ) -> None:
        x, y = pixel(*point)
        draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=color, outline="white", width=2)
        draw.text((x + offset[0], y + offset[1]), label, fill="#283a43", font=small)

    draw.text(
        (36, 28), "Entryway mirror and doorway visibility", fill="#1b2c36", font=heading
    )
    draw.text(
        (38, 75),
        "Text prototype · private world review · one grid square is 1 m",
        fill="#445a63",
        font=body,
    )
    for x in range(-2, 3):
        line([(x, -2), (x, 4.3)], "#dfdfd7", 1)
    for y in range(-2, 5):
        line([(-2.25, y), (2.4, y)], "#dfdfd7", 1)
    line(
        [(-2.25, -2), (-2.25, w.BACK_WALL), (2.4, w.BACK_WALL), (2.4, -2)], "#9d9a8c", 3
    )
    footprint(w.BENCH_SEAT, "#d2b28b", "#8e7358")
    draw.text(
        (pixel(-0.57, 4.0)[0], pixel(-0.57, 4.0)[1] - 3),
        "Shoe bench",
        fill="#4b4235",
        font=small,
    )
    footprint(w.HALL_RUNNER, "#d8e3e4", "#9eafb2")
    draw.text(
        (pixel(-0.53, 1.57)[0] + 5, pixel(-0.53, 1.57)[1]),
        "Runner",
        fill="#46595e",
        font=small,
    )

    cam_x, cam_y, _ = case.VIEWS[0].eye
    target, twin = ((x, w.UMBRELLA_Y) for x in w.POSITIONS.values())

    def crossing(spot: tuple[float, float], y: float) -> float:
        x, base = w.MAT
        return x + (spot[0] - x) * (y - base) / (spot[1] - base)

    left_jamb, right_jamb = w.DOOR_EDGES
    diagram_answers = [
        "A"
        if all(left_jamb < crossing(spot, depth) < right_jamb for depth in w.DOOR_DEPTH)
        else "B"
        for spot in (target, twin)
    ]
    base_answer, twin_answer = diagram_answers
    if diagram_answers != ["A", "B"]:
        raise ValueError(
            "The planned scene no longer exhibits the intended door crossing."
        )
    fraction = (w.MIRROR_X - cam_x) / (2 * w.MIRROR_X - target[0] - cam_x)
    bounce = (w.MIRROR_X, cam_y + fraction * (target[1] - cam_y))
    line([(cam_x, cam_y), bounce, target], "#367f9a")
    line([w.MAT, target], "#34825c")
    hit = (crossing(twin, 0.0), 0.0)
    line([w.MAT, hit], "#a34e4f")
    line([(w.MIRROR_X, 2.805), (w.MIRROR_X, 4.035)], "#367f9a", 8)
    draw.text(
        (pixel(-2.24, 3.5)[0] - 76, pixel(-2.24, 3.5)[1]),
        "Mirror",
        fill="#286380",
        font=small,
    )

    for left, right in ((-2.25, w.DOOR_EDGES[0]), (w.DOOR_EDGES[1], 2.4)):
        line([(left, 0.0), (right, 0.0)], "#776346", 10)
    draw.text(
        (pixel(0.63, 0.0)[0], pixel(0.63, 0.0)[1] + 13),
        "Doorway wall",
        fill="#5c513d",
        font=small,
    )
    mark((cam_x, cam_y), "#367f9a", "Mirror camera", (10, 6))
    mark(target, "#34825c", f"Plant end · {base_answer}", (-20, -26))
    mark(twin, "#a34e4f", f"Cushion end · {twin_answer}", (-72, -26))
    mark(w.MAT, "#596d77", "Striped mat", (-32, 12))
    mark(hit, "#a34e4f", f"Blocked in {twin_answer}", (-97, -29))

    draw.rounded_rectangle((650, 132, 1221, 660), radius=16, fill="#eeeee7")
    draw.text((681, 156), "Evidence plan", fill="#20333e", font=heading)
    cards = (
        ("1   Mirror", "Identifies the umbrella's end by the plant or cushion."),
        ("2   Shoe bench", "Connects the identified end to the runner and floor grid."),
        ("3   Inside door", "Connects the same runner to the wood threshold."),
        (
            "4   Outside landing",
            "Connects the threshold to the mat used for the query.",
        ),
        ("5   Bench side", "Links the bench to the doorway and the terminal hall."),
    )
    for index, (title, description) in enumerate(cards):
        y = 220 + 65 * index
        draw.text((682, y), title, fill="#283a43", font=body)
        draw.text((682, y + 29), description, fill="#46565b", font=small)
    draw.text(
        (682, 557), "Move the umbrella to flip A to B.", fill="#46565b", font=body
    )
    draw.text(
        (682, 592),
        "Omit the mirror view to make both worlds feasible.",
        fill="#46565b",
        font=small,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    draw_prototype(parser.parse_args().output)


if __name__ == "__main__":
    main()
