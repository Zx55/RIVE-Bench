"""Draw the private tabletop plan from the shared cable geometry."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.layout import (
    BADGES,
    OPTIONS,
    PLUGS,
    WORLDS,
    badge,
    geometry,
    path_samples,
)


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    if layout != geometry():
        raise ValueError("The text prototype was supplied a different desk layout.")
    scene = Image.new("RGB", (1210, 630), "#f5f1e9")
    draw = ImageDraw.Draw(scene)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    label = ImageFont.truetype("DejaVuSans.ttf", 17)
    ink = "#243d42"
    draw.text((32, 26), case.title, font=title, fill=ink)
    draw.text(
        (33, 66), "Private top plan with the three original roles", font=label, fill=ink
    )

    def px(x: float, y: float) -> tuple[float, float]:
        return 65 + x, 333 - y * 0.81

    for name, x0, x1, color in (
        ("1 · Buttons and inlet", 0, 320, "#e1e4d3"),
        ("2 · Overpass and both clip banks", 220, 800, "#d4e2e1"),
        ("3 · Plugs and label mat", 695, 1046, "#ead8b9"),
    ):
        draw.rectangle((*px(x0, 256), *px(x1, -256)), fill=color)
        draw.text(px(x0 + 9, 239), name, font=label, fill=ink)
    world = WORLDS["base"]
    for lane, color in enumerate(("#a94438", "#367b94")):
        draw.line(
            [px(x, y) for x, y, _ in path_samples(world, lane)], fill=color, width=6
        )
        x, y = PLUGS[lane]
        u, v = px(x, y)
        draw.rectangle((u - 7, v - 12, u + 20, v + 12), fill=ink)
        for bank in (0, 1):
            hx, hy, _ = badge(bank, lane)
            draw.text(px(hx + 6, hy), BADGES[bank][lane], font=label, fill=ink)
    for name, (x, y) in zip(OPTIONS, world.dots, strict=True):
        u, v = px(x, y)
        draw.ellipse((u - 6, v - 6, u + 6, v + 6), fill="#ae764d")
        draw.text((u, v + 10), name, font=label, fill=ink)
    draw.text(
        (33, 558),
        "Red route is elevated by 163 mm at the crossing. Both cable jackets are black in the originals.",
        font=label,
        fill=ink,
    )
    output.mkdir(parents=True, exist_ok=True)
    scene.save(output / "text-prototype.png")
