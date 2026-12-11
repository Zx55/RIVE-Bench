"""Private end view for the normal text authoring stage."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record


def draw(_case: CaseDefinition, plan: Record, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1080, 780), "#eae4d6")
    canvas = ImageDraw.Draw(img)
    canvas.text(
        (42, 34), "Awning service panel, viewed along the axles", fill="#453e33"
    )
    yd, zd = 430, 386
    for name, values in plan["rollers"].items():
        u = round(530 + yd * values["y"])
        v = round(675 - zd * (values["z"] - 1.25))
        r = round(yd * plan["fabric_radius"])
        color = "#bd8a60" if name == "striped" else "#6c8b81"
        canvas.ellipse((u - r, v - r, u + r, v + r), outline=color, width=7)
        tail = u + r * values["fabric_side"]
        canvas.line((tail, v, tail, v + 225), fill=color, width=11)
        canvas.text((u - 46, v - r - 24), name, fill="#453e33")
        if name == "striped":
            near = u - round(yd * plan["drive_radius"])
            canvas.line((near, v - 4, near, v + 156), fill="#595047", width=3)
            canvas.polygon(
                [(near - 8, v + 150), (near + 8, v + 150), (near, v + 169)],
                fill="#595047",
            )
    img.save(directory / "world-review.png")
