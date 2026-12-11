"""Private plan for the stockroom text authoring command."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record


def draw(_case: CaseDefinition, plan: Record, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (1100, 640), "#ece7d9")
    canvas = ImageDraw.Draw(image)

    def x(m: float) -> int:
        return round(550 + 410 * m)

    left, right = plan["side_faces"]
    roof = (x(left), 185, x(right), 435)
    canvas.rectangle(roof, outline="#786e5a", width=7)
    half = plan["divider_thickness"] / 2
    center = plan["rails"]["offset"]["x"]
    canvas.rectangle((x(center - half), 188, x(center + half), 432), fill="#577f75")
    carton = plan["display_carton"]["width"]
    for i, (start, count) in enumerate(((left, 2), (center + half, 3))):
        for j in range(count):
            low = start + j * carton
            canvas.rectangle(
                (x(low) + 2, 237, x(low + carton) - 2, 355),
                fill="#b9a27e",
                outline="#76674c",
                width=2,
            )
        canvas.text((x(start) + 15, 456), f"{count} fit", fill="#4e473f")
    canvas.text((94, 53), "Stockroom shelf plan", fill="#413b33")
    image.save(directory / "world-review.png")
