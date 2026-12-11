"""Private floor plan and evidence review for the two freight-lift routes."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.artifacts import write_json
from spatial_benchmark.dataset.authoring.diagram import INK
from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.authoring.text import draw_floor_plan
from spatial_benchmark.dataset.cases.case_005_service_corridor.clearance import (
    check_world,
)

CUES = (
    "Match each front badge to its handle.",
    "Bind the handles to the rear wheel spans.",
    "Link the stockroom exit to the two branch entrances.",
    "Identify the offset copy-room doorway and first turn.",
    "Measure the kitchenette throat on the lift route.",
    "Match the copy-room turn to the records opening.",
    "Join both approaches in the freight-lift lobby.",
    "Register the transverse doorway and west turning area.",
    "Join the door approaches across the dispatch floor.",
    "Bound both cart lengths between the parking bars.",
    "Register the records exit with the west side of the lift lobby.",
    "Connect the kitchenette entrance to its narrow threshold.",
)


def draw_case(case: CaseDefinition, layout: Record, output: Path) -> None:
    outcomes = check_world(layout, False)
    cart_boxes = [
        {
            "kind": "target",
            "center": (cart["x"], layout["stock_y"], layout["cart_top"] / 2),
            "size": (cart["width"], layout["cart_length"], layout["cart_top"]),
        }
        for cart in layout["carts"]
    ]
    branches = outcomes["base"]["journeys"]["yellow"]["routes"]
    paths = {
        color: [(x / 1000, y / 1000) for x, y in branches[name]["path"]]
        for color, name in (("#346f56", "copy"), ("#ac6337", "kitchen"))
    }
    draw_floor_plan(
        case, layout | {"boxes": layout["boxes"] + cart_boxes}, output, paths=paths
    )
    path = output / "text-prototype.png"
    with Image.open(path) as base:
        canvas = base.convert("RGB")

    draw = ImageDraw.Draw(canvas)
    body = ImageFont.truetype("DejaVuSans.ttf", 18)
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)
    draw.rounded_rectangle((574, 112, 1155, 760), 18, fill="#eeece3")
    draw.text((602, 141), "Private evidence plan", fill=INK, font=heading)
    for view, cue in zip(case.views("prototype"), CUES, strict=True):
        y = 184 + (view.id - 1) * 37
        draw.text((601, y), f"{view.id:02d}  {cue}", fill=INK, font=body)
    for index, (variant, result) in enumerate(outcomes.items()):
        caption = f"{variant.title()} · {result['answer']}"
        draw.text((602, 640 + index * 35), caption, fill=INK, font=body)
    canvas.save(path)
    write_json(
        output / "text-review.json", {"candidate_roles": CUES, "outcomes": outcomes}
    )
