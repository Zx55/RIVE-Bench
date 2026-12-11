"""Draw the complete specimen footprints against the installed hood step."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import clearance


def draw(_case: CaseDefinition, layout: Record, root: Path) -> None:
    world = layout["worlds"]["base"]
    items = clearance(world)["options"]
    scene = Image.new("RGB", (1260, 890), "#ece6d3")
    pen = ImageDraw.Draw(scene)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 34)
    label = ImageFont.truetype("DejaVuSans.ttf", 20)
    ink = "#25423a"
    pen.text((38, 37), "Specimen hood · installed footprint", font=title, fill=ink)
    size = 2.75
    for i, (k, data) in enumerate(world["specimens"].items()):
        x, y = (48 + (i % 2) * 620, 134 + (i // 2) * 377)
        w, h = (world["width"] * size, world["height"] * size)
        s = world["ceiling_break"] * size
        pen.rectangle((x, y, x + w, y + h), fill="#e1e2c7", outline=ink, width=3)
        pen.rectangle((x, y, x + s, y + h), fill="#b5b6a0", outline=ink, width=2)
        a, b = (data["center"][0] * size + x, y + h - data["center"][1] * size)
        r = data["radius"] * size
        plane = data["level"]
        result = "clear" if items[k]["clear"] else "interferes"
        pen.ellipse(
            (a - r, b - r, a + r, b + r),
            fill="#e9aa79" if plane == "high" else "#9fbaa4",
            outline=ink,
            width=3,
        )
        pen.text((x + 8, y + h + 8), f"{k} · {plane} · {result}", font=label, fill=ink)
    root.mkdir(parents=True, exist_ok=True)
    scene.save(root / "world-review.png")
