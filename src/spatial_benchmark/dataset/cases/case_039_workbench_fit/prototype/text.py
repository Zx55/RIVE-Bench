"""Private workbench diagram and matched intervention record."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.artifacts import write_json
from spatial_benchmark.dataset.authoring.diagram import INK
from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_039_workbench_fit.layout import world_query
from spatial_benchmark.dataset.cases.case_039_workbench_fit.prototype.diagram import (
    diagram,
)

INTERVENTION = "Bring the backstop forward while leaving the front opening unchanged."


def draw_text(spec: CaseDefinition, layout: Record, root: Path) -> None:
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 32)
    body = ImageFont.truetype("DejaVuSans.ttf", 19)
    small = ImageFont.truetype("DejaVuSans.ttf", 15)
    truths = {name: world_query(name == "twin") for name in layout}
    if {item["answer"] for item in truths.values()} != {"A", "B"}:
        raise ValueError(f"No opposite-answer worlds for {spec.id}.")
    image = Image.new("RGB", (1170, 560), "#faf9f5")
    draw = ImageDraw.Draw(image)
    draw.text((28, 25), spec.title, fill=INK, font=heading)
    draw.text(
        (30, 71),
        "Text prototype · private diagram and hypotheses",
        fill="#62717a",
        font=body,
    )
    for index, (name, truth) in enumerate(truths.items()):
        left = 30 + index * 345
        draw.rounded_rectangle((left, 125, left + 325, 452), 13, fill="#eeeee8")
        choice = "Fits" if truth["answer"] == "A" else "Depth blocked"
        draw.text((left + 18, 147), f"{name.title()} · {choice}", fill=INK, font=body)
        diagram(draw, name == "twin", left)
    draw.rounded_rectangle((720, 125, 1140, 452), 13, fill="#e7ebe8")
    draw.text((740, 148), "Evidence plan", fill=INK, font=body)
    for index, cue in enumerate(spec.text_stage["evidence"]):
        draw.text((740, 193 + index * 55), f"{index + 1}  {cue}", fill=INK, font=small)
    draw.text(
        (740, 379), "Withhold the side view to test ambiguity.", fill=INK, font=small
    )
    draw.text((30, 491), INTERVENTION, fill=INK, font=small)
    folder = root / spec.id
    folder.mkdir(parents=True, exist_ok=True)
    image.save(folder / "text-prototype.png")
    review = {
        "world_queries": truths,
        "question": spec.question,
        "proposed_removed_view": 5,
        "review": "The authored worlds have opposite labels. The image-evidence and cue-removal checks are pending the rendered prototype.",
    }
    write_json(folder / "text-review.json", review)
    write_json(root / "text-review.json", {spec.id: truths})
