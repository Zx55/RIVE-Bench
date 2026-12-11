"""Map the authored courtyard and sightline envelopes to the private BEV."""

from itertools import product
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.authoring.text import draw_floor_plan


def rectangle(label: str, x: list[int], y: list[int], top: int, kind: str) -> Record:
    return {
        "id": label,
        "center": [(x[0] + x[1]) / 2000, (y[0] + y[1]) / 2000, top / 2000],
        "size": [(x[1] - x[0]) / 1000, (y[1] - y[0]) / 1000, top / 1000],
        "kind": kind,
    }


def draw_garden(case: CaseDefinition, layout: Record, output: Path) -> None:
    base = layout["worlds"]["base"]
    ox, oy = base["east"], base["north"]
    boxes = [rectangle("Opaque raised sowing bed", ox, oy, 1000, "furniture")]
    a, b = layout["trellis_limits_x_mm"]
    sections = [a, *(v for span in base["openings"] for v in span), b]
    boxes.extend(
        rectangle(
            "Opaque trellis panel",
            [x0, x1],
            layout["screen_faces_y_mm"],
            layout["trellis_top_z_mm"],
            "wall",
        )
        for x0, x1 in zip(sections[::2], sections[1::2], strict=True)
    )
    boxes.extend(
        rectangle(f"Mount {key}", [x - 180, x + 180], [y - 180, y + 180], 50, "fixture")
        for key, (x, y) in zip("ABCD", base["cameras"], strict=True)
    )
    plan = {
        "regions": [
            {"id": "exterior-walkway", "corners": [(-1.5, -6.8), (11.7, 0)]},
            {"id": "inside-garden", "corners": [(-1.5, 0), (11.7, 8.5)]},
        ],
        "boxes": boxes,
    }
    corners = [(x / 1000, y / 1000) for x, y in product(ox, oy)]
    camera_x, camera_y = base["cameras"][1]
    c = (camera_x / 1000, camera_y / 1000)
    path = tuple(v for target in corners for v in (c, target))
    draw_floor_plan(case, plan, output, paths={"#247346": path})
