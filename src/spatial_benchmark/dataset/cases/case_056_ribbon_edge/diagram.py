"""Develop the four direct edge arcs in the common chart for author review."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import audit


def draw(_case: CaseDefinition, layout: Record, root: Path) -> None:
    world = layout["worlds"]["base"]
    page = Image.new("RGB", (1470, 780), "#ede8d9")
    draw = ImageDraw.Draw(page)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 32)
    text = ImageFont.truetype("DejaVuSans.ttf", 19)
    ink = "#2a3b35"
    draw.text(
        (43, 32), "Ribbon-edge repair · private path development", font=title, fill=ink
    )
    draw.text(
        (45, 86),
        "Four observable straight edges form one rim after the right-hand exchange.",
        font=text,
        fill=ink,
    )
    origin, step = 267, 1.06
    x1 = origin + step * 950
    pos = {
        ("upper", 0): 207,
        ("upper", 1): 287,
        ("lower", 0): 488,
        ("lower", 1): 568,
    }
    for (stage, edge), y in pos.items():
        draw.line(((origin, y), (x1, y)), fill="#86785d", width=6)
        draw.text(
            (100, y - 10),
            f"{stage.capitalize()} {'green' if edge == 0 else 'plain'}",
            font=text,
            fill=ink,
        )
        for letter, (side, at) in world[f"{stage}_clasps"].items():
            if side != edge:
                continue
            x = origin + step * at
            draw.ellipse(
                (x - 8, y - 8, x + 8, y + 8),
                fill="#a47a3d" if stage == "upper" else "#77897f",
            )
            draw.text((x - 6, y - 32), letter, font=text, fill=ink)
    for j, x, order in ((0, origin, 0), (1, x1, 1)):
        for edge in (0, 1):
            y0 = pos["upper", edge]
            y1 = pos["lower", edge ^ order]
            dx = (-1 if j == 0 else 1) * (25 + edge * 22)
            draw.line(
                ((x, y0), (x + dx, y0), (x + dx, y1), (x, y1)), fill="#517759", width=3
            )
        draw.text(
            (x - 26, 635), f"{world['return_lengths'][j]} mm", font=text, fill=ink
        )
    statistics = audit()["base"]["options"]
    for idx, (letter, row) in enumerate(statistics.items()):
        x = 98 + 345 * idx
        draw.text(
            (x, 709),
            f"{letter}  {row['nominal']['distance_mm']:.0f} mm   {'fits' if row['fits'] else 'too far'}",
            font=text,
            fill=ink,
        )
    root.mkdir(parents=True, exist_ok=True)
    page.save(root / "world-review.png")
