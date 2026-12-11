"""Generate the private geometry and survey layout for this gallery."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    canvas = Image.new("RGB", (1320, 640), "#f8f7f1")
    art = ImageDraw.Draw(canvas)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 29)
    labels = ImageFont.truetype("DejaVuSans.ttf", 17)
    ink = "#27383d"

    def p(x: int | float, y: int | float) -> tuple[float, float]:
        return (85 + x * 0.040, 270 - y * 0.040)

    for x in range(-1000, 30001, 1000):
        art.line((p(x, -6600), p(x, 4400)), fill="#e0ded6", width=1)
    for y in range(-7000, 6001, 1000):
        art.line((p(-1000, y), p(30000, y)), fill="#e0ded6", width=1)

    world = layout["worlds"]["base"]
    left, right, total = world["left"], world["total"] - world["right"], world["total"]
    mid = ((left + right) / 2, layout["core_centerline_y"])

    for a, b, fill, name in (
        (0, left, "#91b9a5", "Green recess"),
        (left, right, "#a8adb3", "Hidden masonry"),
        (right, total, "#9cb0cb", "Blue recess"),
    ):
        art.rectangle(
            (*p(a, layout["casing_width"]), *p(b, 0)), fill=fill, outline=ink, width=2
        )
        art.text(p((a + b) / 2, 3100), name, font=labels, anchor="mm", fill=ink)

    for letter, (x, y) in zip(case.options, world["sockets"], strict=True):
        u, v = p(x, y)
        art.line((p(*mid), (u, v)), fill="#627882", width=2)
        art.ellipse((u - 8, v - 8, u + 8, v + 8), fill="#b08445", outline=ink)
        art.text((u + 12, v + 4), letter, font=labels, fill=ink)
    u, v = p(*mid)
    art.ellipse((u - 7, v - 7, u + 7, v + 7), fill="#963f38")
    art.line((p(-820, mid[1]), p(0, mid[1])), fill="#a77822", width=5)

    art.text((43, 22), case.title, font=title, fill=ink)
    art.text((43, 56), "Private plan in 0.35 m floor tiles", font=labels, fill=ink)
    art.text(
        (43, 574),
        "Adjacent survey zones · green-end recess · registered facing and aisle · blue-end recess",
        font=labels,
        fill=ink,
    )
    output.mkdir(parents=True, exist_ok=True)
    canvas.save(output / "text-prototype.png")
