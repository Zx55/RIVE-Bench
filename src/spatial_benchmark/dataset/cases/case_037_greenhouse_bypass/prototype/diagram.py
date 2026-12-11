"""Draw a private plan directly from the metric pipe runs."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_037_greenhouse_bypass.layout import CROSSINGS


def draw_plan(case: CaseDefinition, layout: Record, output: Path) -> None:
    paper = "#f6f5ed"
    ink = "#303e3e"
    pipe = "#3b6766"
    raised = "#73a78b"
    service = "#bd641e"
    image = Image.new("RGB", (1260, 870), paper)
    draw = ImageDraw.Draw(image)
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    text = ImageFont.truetype("DejaVuSans.ttf", 16)
    small = ImageFont.truetype("DejaVuSans.ttf", 13)

    def xy(x: int, y: int) -> tuple[float, float]:
        return 91 + x * 0.085, 662 - y * 0.085

    def line(path: list[list[int]], color: str, width: int) -> None:
        draw.line([xy(x, y) for x, y in path], fill=color, width=width, joint="curve")

    def dot(x: int, y: int, fill: str) -> None:
        px, py = xy(x, y)
        draw.ellipse((px - 6, py - 6, px + 6, py + 6), fill=fill, outline=pipe, width=2)

    draw.text((28, 24), case.title, font=heading, fill=ink)
    draw.text((28, 66), "Private plan · units in meters", font=text, fill=ink)
    for x in range(14):
        line([[x * 1000, -2100], [x * 1000, 6550]], "#e1e2d7", 1)
        draw.text(xy(x * 1000, -2160), str(x), font=small, fill=ink, anchor="mt")
    for y in range(-2, 7):
        line([[-380, y * 1000], [13150, y * 1000]], "#e1e2d7", 1)
        draw.text(xy(-420, y * 1000), str(y), font=small, fill=ink, anchor="rm")

    for run in layout["runs"].values():
        line(run, pipe, 7)
    for name, view, joined in zip(
        CROSSINGS, (2, 3, 4, 5), layout["states"]["base"]["joins"], strict=True
    ):
        x, y = layout["crossings"][name]["center"]
        if joined:
            dot(x, y, pipe)
        else:
            lift = layout["rise_inner_mm"]
            line([[x, y - 254], [x, y + 254]], paper, 21)
            line([[x, y - 790], [x, y + 790]], pipe, 7)
            line([[x, y - lift], [x, y + lift]], raised, 7)
        draw.text(xy(x + 190, y - 220), f"{name} · image {view}", font=small, fill=ink)
    dot(*layout["tee"], pipe)

    xa, xb = layout["spool_x"]
    for run, y in layout["spools"].items():
        tagged = run == layout["states"]["base"]["service"]
        color, label = (
            (service, "SERVICE · image 1") if tagged else ("#a49b85", "Untreated spool")
        )
        line([[xa, y], [xb, y]], color, 10)
        draw.text(
            xy((xa + xb) // 2, y + 165), label, font=small, fill=color, anchor="ms"
        )
    for label, (_, (x, y)) in layout["terminals"].items():
        dot(x, y, paper)
        draw.text(xy(x, y + 160), label, font=text, fill=ink, anchor="ms")
    for x, y in layout["caps"].values():
        px, py = xy(x, y)
        draw.rectangle((px - 5, py - 5, px + 5, py + 5), fill=pipe)
    for label, (_, (x, y)) in layout["plates"].items():
        px, py = xy(x, y)
        draw.rounded_rectangle(
            (px - 13, py - 9, px + 13, py + 9), 3, fill="#dce7db", outline=pipe
        )
        draw.text((px, py), label, font=small, fill=ink, anchor="mm")
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "text-prototype.png")
