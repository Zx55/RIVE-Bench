"""Draw the private metric plan using the same layout as rendering and Lean."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

COLORS = {"A": "#148b80", "B": "#246bc4", "C": "#b04d7b", "D": "#a56727"}
PLANES = ((0, 1, "PLAN  x–y"), (0, 2, "FRONT  x–z"), (1, 2, "SIDE  y–z"))


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    world = layout["worlds"]["base"]
    out = Image.new("RGB", (1500, 630), "#f6f5ef")
    draw = ImageDraw.Draw(out)
    draw.text(
        (27, 20),
        f"{case.title} · private metric plan",
        font_size=30,
        fill="#20383a",
    )
    draw.text(
        (27, 65),
        f"One interval is {layout['unit_mm']} mm. The lettered lines trace the guide-center axes.",
        font_size=19,
        fill="#3c5352",
    )
    pitch = 86
    divisions = layout["extent_units"]
    for index, (axis_a, axis_b, title) in enumerate(PLANES):
        x, top = 32 + index * 493, 141
        right, y = x + divisions * pitch, top + divisions * pitch
        draw.text((x, top - 34), title, font_size=22, fill="#284749")
        draw.rectangle((x, top, right, y), outline="#6e9692", fill="#eaece3", width=2)
        for joint in range(1, divisions):
            draw.line((x + joint * pitch, top, x + joint * pitch, y), fill="#c5d1c4")
            draw.line(
                (x, top + joint * pitch, right, top + joint * pitch), fill="#c5d1c4"
            )
        for letter, (near, far) in world["guides"].items():
            u, v = x + near[axis_a] * pitch, y - near[axis_b] * pitch
            s, t = x + far[axis_a] * pitch, y - far[axis_b] * pitch
            draw.line((u, v, s, t), fill=COLORS[letter], width=4)
            draw.text((u + 7, v - 10), letter, font_size=18, fill=COLORS[letter])
        for number, point in enumerate(world["balls"], 1):
            u, v = x + point[axis_a] * pitch, y - point[axis_b] * pitch
            radius = layout["ball_radius_units"] * pitch
            draw.ellipse(
                (u - radius, v - radius, u + radius, v + radius),
                fill="#ded3ba",
                outline="#614e3b",
                width=2,
            )
            draw.text((u, v), str(number), font_size=19, fill="#45382d", anchor="mm")
    centers = "     ".join(
        f"{i + 1}: ({x},{y},{z})" for i, (x, y, z) in enumerate(world["balls"])
    )
    draw.text((30, 593), f"Centers (x,y,z)    {centers}", font_size=18, fill="#3c5352")
    output.mkdir(parents=True, exist_ok=True)
    out.save(output / "world-review.png")
