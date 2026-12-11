"""Private route and probe charts rendered from the candidate layout."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import result, vertices


def text(draw, pos, value, size, color, anchor=None, heavy=False):
    face = "DejaVuSans-Bold.ttf" if heavy else "DejaVuSans.ttf"
    from PIL.ImageFont import truetype

    draw.text(pos, value, fill=color, font=truetype(face, size), anchor=anchor)


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    dimensions = {
        key: layout[key] for key in ("die_half_width", "pad_radius", "probe_radius")
    }
    config = layout["worlds"]["base"] | dimensions
    world = result(config)
    alt = result(layout["worlds"]["omit_4"] | dimensions)
    picture = Image.new("RGB", (1380, 690), "#f0eee5")
    draw = ImageDraw.Draw(picture)
    text(
        draw, (31, 23), f"{case.title} · private metric plan", 33, "#284349", heavy=True
    )
    text(
        draw,
        (31, 78),
        f"Grid spacing {2 * dimensions['die_half_width'] * layout['units_mm']} mm. Two channels share only START and DOCK",
        19,
        "#43615f",
    )
    dot_colors = ("#b45132", "#248291")
    for i, word in enumerate(config["routes"]):
        points = [(136 + 120 * x, 561 - 120 * y) for x, y in vertices(word)]
        draw.line(points, width=16, fill=dot_colors[i], joint="curve")
        for j, (x, y) in enumerate(points):
            draw.ellipse(
                (x - 17, y - 17, x + 17, y + 17),
                fill=dot_colors[i],
                outline="#f2ead4",
                width=3,
            )
            text(draw, (x, y), str(j), 16, "#ffffff", "mm", True)
    text(draw, (54, 587), "START", 18, "#344e49", heavy=True)
    text(draw, (514, 168), "DOCK", 18, "#344e49", heavy=True)
    text(
        draw,
        (31, 629),
        f"Mounted gate   {world['route']}   ·   Closed branch   {alt['route']}",
        20,
        "#43534c",
    )
    x0 = 680
    for row, heading in enumerate(
        ("Probe", "Start-frame target", "Nearest center", "Contact")
    ):
        text(
            draw, (x0 + (0, 97, 335, 523)[row], 159), heading, 17, "#526762", heavy=True
        )
    for i, (letter, data) in enumerate(world["probes"].items()):
        y = 207 + 71 * i
        draw.rounded_rectangle(
            (x0 - 10, y - 7, x0 + 610, y + 46),
            radius=9,
            fill="#e1e5da",
            outline="#c2cdc0",
            width=1,
        )
        text(draw, (x0, y), letter, 23, "#2e4f4f", heavy=True)
        text(draw, (x0 + 97, y), str(data["body_point"]), 20, "#34494b")
        text(
            draw,
            (x0 + 335, y),
            f"{data['nearest_pad_sq_distance'] ** 0.5 * layout['units_mm']:.1f} mm",
            20,
            "#34494b",
        )
        text(
            draw,
            (x0 + 523, y),
            "YES" if data["contact"] else "NO",
            20,
            "#34494b",
            heavy=True,
        )
    text(draw, (x0, 541), "The two routes orient the same face upward.", 20, "#43534c")
    text(draw, (x0, 576), "Their final yaw differs by a half turn.", 20, "#43534c")
    text(
        draw,
        (x0, 617),
        f"Mounted branch gives {world['answer']}; other branch gives {alt['answer']}.",
        20,
        "#43534c",
    )
    output.mkdir(parents=True, exist_ok=True)
    picture.save(output / "world-review.png")
