"""Draw the private signed floor map of the mooring rig and its cleat tests."""

from PIL import Image, ImageDraw, ImageFont

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import at, sum_pull

COLORS = {
    "red": "#b54437",
    "teal": "#167e7a",
    "A": "#a85432",
    "B": "#396894",
    "C": "#765b86",
    "D": "#437a58",
}
INK = "#313c3c"


def view(x: float, y: float) -> tuple[float, float]:
    return (543 + x * 102, 770 - y * 102)


def note(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    color: str = INK,
    size: int = 20,
    bold: bool = False,
) -> None:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
    draw.text(xy, text, font=font, fill=color)


def dot(draw: ImageDraw.ImageDraw, xy: tuple[float, float], c: str, r: int = 9) -> None:
    x, y = xy
    draw.ellipse((x - r, y - r, x + r, y + r), fill=c)


def draw_text(_case: CaseDefinition, config: Record, out: Path) -> None:
    world = config["worlds"]["base"]
    out.mkdir(parents=True, exist_ok=True)
    panel = Image.new("RGB", (1470, 1130), "#f1eee3")
    draw = ImageDraw.Draw(panel)
    note(draw, (32, 24), "Mooring pull test", size=39, bold=True)
    note(draw, (34, 79), "Private plan · metres from the ring", size=25)
    for n in range(-5, 5):
        draw.line([view(n, -2.9), view(n, 5.91)], fill="#d6d3c8")
    for n in range(-2, 7):
        draw.line([view(-5.2, n), view(4.22, n)], fill="#d6d3c8")
    draw.rectangle(
        [view(-2.28, 0.0), view(2.28, -2.88)], fill="#d2d7d2", outline="#8d9998"
    )
    note(draw, view(-2.04, -2.40), "Opaque return hood", "#455553")
    draw.line([view(0, -1.12), view(0, 5.95)], fill="#9e784a", width=4)
    draw.line([view(-4.62, 5.76), view(1.17, 5.76)], fill="#5a6664", width=6)
    note(draw, view(-1.22, 5.94), "Rear service screen", "#455553", 17)

    for letter, pair in world["cleat_pairs"].items():
        for direction, length in pair:
            endpoint = view(*at(direction, length))
            draw.line([view(0, 0), endpoint], width=2, fill=COLORS[letter])
            dot(draw, endpoint, COLORS[letter], 7)
            note(
                draw,
                (endpoint[0] + 12, endpoint[1] - 12),
                letter,
                COLORS[letter],
                19,
                True,
            )

    for rope, guide in world["guides"].items():
        point = at(guide["angle"], guide["radius"])
        tower = tuple(world["winch_locations"][rope])
        draw.line([view(0, 0), view(*point), view(*tower)], fill=COLORS[rope], width=5)
        dot(draw, view(*point), COLORS[rope])
        dot(draw, view(*tower), COLORS[rope], 11)
        note(
            draw,
            view(tower[0] - 0.28, tower[1] - 0.31),
            str(world["blocks"][rope]),
            size=23,
            bold=True,
        )

    v = sum_pull(world)
    p = view(1.42 * v[0], 1.42 * v[1])
    draw.line([view(0, 0), p], fill=INK, width=6)
    draw.polygon((p, (p[0] - 6, p[1] + 21), (p[0] + 13, p[1] + 17)), fill=INK)
    dot(draw, view(0, 0), "#a1782c", 11)
    note(draw, view(0.35, -0.30), "Ring", "#5f471c", 19, True)

    draw.rounded_rectangle((991, 134, 1426, 1025), radius=13, fill="#e4e5dc")
    note(draw, (1020, 171), "Recorded loads", size=26, bold=True)
    note(draw, (1022, 222), "Red     one unit     (0.8, 0.6)", COLORS["red"], 20)
    note(draw, (1022, 261), "Teal   two units   (−0.6, 0.8)", COLORS["teal"], 20)
    note(draw, (1022, 339), "Resultant  (−0.4, 2.2)", size=24, bold=True)
    note(draw, (1022, 378), "Direction  100.30° in this plan", size=20)
    note(draw, (1022, 415), "Hidden pull points the other way.", size=20)
    for i, row in enumerate(
        ("A       21°–69°", "B       55°–91°", "C       92°–141°", "D       110°–164°")
    ):
        note(draw, (1022, 521 + 49 * i), row, COLORS["ABCD"[i]], 25, i == 2)
    note(draw, (1022, 787), "Only C spans the resultant.", size=22, bold=True)
    note(draw, (1022, 849), "Cleat lengths play no role in", size=18)
    note(draw, (1022, 880), "the two free tension magnitudes.", size=18)
    panel.save(out / "world-review.png")
