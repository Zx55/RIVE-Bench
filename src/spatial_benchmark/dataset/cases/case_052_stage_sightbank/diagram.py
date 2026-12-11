"""Draw the measured-plan and projected-pair diagrams for authors."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import evaluate, station

PALETTE = {"A": "#b46930", "B": "#378373", "C": "#9e5677", "D": "#51649c"}
INK = "#293738"


def text(
    canvas: ImageDraw.ImageDraw,
    pos: tuple[float, float],
    value: str,
    size: int = 19,
    color: str = INK,
    bold: bool = False,
) -> None:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
    canvas.text(pos, value, fill=color, font=font)


def floor_xy(x: float, y: float) -> tuple[float, float]:
    return (457 + x * 51, 740 - y * 48)


def cross_section_axis(u: float, v: float) -> tuple[float, float]:
    return (1171 + 315 * u, 561 - 620 * v)


def dot(
    canvas: ImageDraw.ImageDraw,
    at: tuple[float, float],
    c: str,
    radius: int = 5,
) -> None:
    x, y = at
    canvas.ellipse((x - radius, y - radius, x + radius, y + radius), fill=c)


def draw_text(_case: CaseDefinition, config: Record, out: Path) -> None:
    w = config["worlds"]["base"]
    out.mkdir(parents=True, exist_ok=True)
    result = evaluate(w)
    e = station(w)
    panel = Image.new("RGB", (1500, 1080), "#f5f1e9")
    d = ImageDraw.Draw(panel)
    text(d, (32, 23), "Stage sightbank", 39, bold=True)
    text(d, (35, 78), "Private plan and projected centerlines", 24)
    for x in range(-7, 8):
        d.line((floor_xy(x, -5), floor_xy(x, 9)), fill="#dcd9d0")
    for y in range(-5, 10):
        d.line((floor_xy(-7, y), floor_xy(7, y)), fill="#dcd9d0")
    chart = w["chart_datums"]
    d.line(
        (floor_xy(-7, chart["cross_y"]), floor_xy(7, chart["cross_y"])),
        fill="#be995e",
        width=2,
    )
    d.line(
        (floor_xy(chart["cross_x"], -5), floor_xy(chart["cross_x"], 9)),
        fill="#739594",
        width=2,
    )
    d.rectangle(
        [floor_xy(-1.5, 1.6), floor_xy(1.45, -0.90)], outline="#51817a", width=2
    )
    for letter, row in w["pairs"].items():
        a, b, y, z = row["front"]
        c, f, yy, z0, z1 = row["back"]
        color = PALETTE[letter]
        for x0, x1, y0 in ((a, b, y), (c, f, yy)):
            d.line((floor_xy(x0, y0), floor_xy(x1, y0)), fill=color, width=5)
            dot(d, floor_xy(x0, y0), color)
            dot(d, floor_xy(x1, y0), color)
            text(d, floor_xy(x0, y0 + 0.5), letter, 18, color, True)

    for kind, c in (("red", "#bb4d43"), ("blue", "#328090")):
        group = w["stripes"][kind]
        for (a, b), (location, _z) in zip(
            group["extents"], group["planes"], strict=True
        ):
            p, q = (
                ((a, location), (b, location))
                if kind == "red"
                else ((location, a), (location, b))
            )
            d.line((floor_xy(*p), floor_xy(*q)), fill=c, width=7)
    dot(d, floor_xy(*w["height_stand"]), "#b38944", 8)
    dot(d, floor_xy(e[0], e[1]), INK, 8)
    text(d, floor_xy(e[0] + 0.21, e[1] + 0.21), "Eye", 19, bold=True)
    text(d, (123, 175), "Signed floor plan", 23, bold=True)

    d.rounded_rectangle((861, 153, 1474, 1017), 15, fill="#e9eae2")
    text(d, (899, 195), "Projection from recovered station", 25, bold=True)
    position = ", ".join(f"{round(coord + 0.0, 2):.2f}" for coord in e)
    text(d, (898, 238), f"Eye at ({position}) m", 21)

    def from_eye(x: float, y: float, z: float) -> tuple[float, float]:
        depth = y - e[1]
        return cross_section_axis((x - e[0]) / depth, (z - e[2]) / depth)

    d.line((cross_section_axis(-0.85, 0), cross_section_axis(0.86, 0)), fill="#a5b0aa")
    for letter, row in w["pairs"].items():
        a, b, y, z = row["front"]
        c, f, yy, z0, z1 = row["back"]
        color = PALETTE[letter]
        near = [from_eye(p, y, z) for p in (a, b)]
        far = [from_eye(c, yy, z0), from_eye(f, yy, z1)]
        d.line(near, fill=color, width=8)
        d.line(far, fill=color, width=5)
        text(
            d,
            (min(p[0] for p in near), max(p[1] for p in near) + 25),
            letter,
            24,
            color,
            True,
        )
        if result["rows"][letter]["crosses"]:
            x = result["rows"][letter]["crossing_x_front"]
            dot(d, from_eye(x, y, z), INK, 5)

    text(d, (900, 743), "A  crosses the line beyond the rod", 19, PALETTE["A"])
    text(d, (900, 789), "B  strict centerline crossing", 19, PALETTE["B"])
    text(d, (900, 835), "C  the rear rod stays above it", 19, PALETTE["C"])
    text(d, (900, 881), "D  strict centerline crossing", 19, PALETTE["D"])
    panel.save(out / "world-review.png")
