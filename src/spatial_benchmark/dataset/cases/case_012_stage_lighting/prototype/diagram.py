"""Draw the workshop layout and both optical paths from the frozen geometry."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.authoring.text import draw_floor_plan
from spatial_benchmark.dataset.cases.case_012_stage_lighting.layout import carts, state


def draw_workshop(case: CaseDefinition, layout: Record, output: Path) -> None:
    world = state("base")
    x, y = world["disk_x"], world["disk_y"]
    disk = (x, y)
    cx, cy, _ = layout["cameras"][0]["location"]
    lamp = (world["lamp"], 0.0)
    reflected = (2 * world["mirror"] - x, y)
    frac = (world["mirror"] - cx) / (reflected[0] - cx)
    bounce = (world["mirror"], cy + frac * (y - cy))
    sx = layout["receiver"]["x"]
    shadow = (sx, y * (lamp[0] - sx) / (lamp[0] - x))

    boxes = [
        {
            "id": "receiver",
            "center": [sx, sum(layout["receiver"]["y_span"]) / 2, 1.3],
            "size": [
                0.10,
                layout["receiver"]["y_span"][1] - layout["receiver"]["y_span"][0],
                2.5,
            ],
            "kind": "wall",
        },
        {
            "id": "mirror",
            "center": [world["mirror"], sum(layout["mirror"]["y_span"]) / 2, 1.3],
            "size": [
                0.10,
                layout["mirror"]["y_span"][1] - layout["mirror"]["y_span"][0],
                0.94,
            ],
            "kind": "furniture",
        },
    ]
    for candidate in carts(world):
        lateral = candidate.half_width * 2
        size = [lateral, 0.8, 0.8] if candidate.north else [0.8, lateral, 0.8]
        boxes.append(
            {
                "id": f"cart-{candidate.label}",
                "center": [candidate.x, candidate.y, 0.4],
                "size": size,
                "kind": "furniture",
            }
        )
    workshop = {
        "regions": [
            {"id": "lighting-workshop", "corners": [[-7.4, -4.6], [12.0, 10.6]]}
        ],
        "boxes": boxes,
    }
    draw_floor_plan(
        case,
        workshop,
        output,
        paths={
            "#b64442": ((cx, cy), bounce, disk),
            "#248478": (lamp, disk, shadow),
        },
    )
