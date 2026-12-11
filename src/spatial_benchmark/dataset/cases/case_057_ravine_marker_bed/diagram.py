"""Draw the two candidate planes and remote endpoint distances in a private plan."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import evaluate

COLORS = {"A": "#a26446", "B": "#397f8e", "C": "#964e53", "D": "#667148"}


def text(
    canvas: ImageDraw.ImageDraw,
    at: tuple[int, int],
    label: str,
    size: int = 20,
    fill: str = "#303932",
    bold: bool = False,
) -> None:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    canvas.text(at, label, font=ImageFont.truetype(name, size), fill=fill)


def plan(x: float, y: float) -> tuple[int, int]:
    return round(446 + 44 * x), round(533 - 46 * y)


def draw_text(_case: CaseDefinition, config: Record, out: Path) -> None:
    w = config["worlds"]["base"]
    table = evaluate(w)
    out.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1340, 834), "#f5eee2")
    d = ImageDraw.Draw(img)
    text(d, (29, 21), "Ravine marker bed", 34, bold=True)
    text(d, (32, 68), "Private quarry plan  ·  metres and signed heights", 23)
    for n in range(-6, 9):
        d.line([plan(n, -5), plan(n, 7)], fill="#dcd5c8")
        d.line([plan(-6, n), plan(8, n)], fill="#dcd5c8")
    d.line([plan(-6, 0), plan(8, 0)], fill="#b08152", width=2)
    d.line([plan(0, -5), plan(0, 7)], fill="#4c818c", width=2)
    d.line([plan(-5.2, 0), plan(-0.47, 0)], fill="#7d6856", width=7)
    d.line([plan(0, 1), plan(0, 6)], fill="#7d6856", width=7)
    text(d, (92, 501), "Image 1", 20, "#5a5147", True)
    text(d, (455, 258), "Image 2", 20, "#5a5147", True)
    for letter, ends in w["probe_points"].items():
        coords = [plan(x, y) for x, y, z in ends]
        d.line(coords, fill=COLORS[letter], width=3)
        for x, y in coords:
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=COLORS[letter])
        x, y = coords[0]
        text(d, (x + 8, y - 26), letter, 19, COLORS[letter], True)
    d.rounded_rectangle((837, 137, 1312, 744), 12, fill="#e8e3d5")
    text(d, (866, 164), "Reconstructed center planes", 25, bold=True)
    text(d, (866, 218), "Lower   z = .255x + .195y + 1.815", 20, bold=True)
    text(d, (866, 258), "Upper   z = .255x + .195y + 2.9025", 20)
    text(d, (866, 318), "Image 3 selects rust below sage.", 20)
    for i, (label, row) in enumerate(table["probes"].items()):
        a, b = row["signed_offset_m"]
        text(
            d,
            (866, 390 + i * 70),
            f"{label}     {a:+.3f} m     {b:+.3f} m",
            22,
            COLORS[label],
            row["crosses"],
        )
    img.save(out / "world-review.png")
