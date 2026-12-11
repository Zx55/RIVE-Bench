"""Private metric summary of the void moments and the four support polygons."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .geometry import DATA, ROOT, audit


def inset_outline(outer: list[float], inner: list[float]) -> list[tuple[float, float]]:
    x, X, y, Y = outer
    a, A, b, B = inner
    if a == x:
        return [(A, y), (X, y), (X, Y), (x, Y), (x, B), (A, B)]
    return [(x, y), (X, y), (X, b), (a, b), (a, Y), (x, Y)]


COLORS = {
    "outside": "#b06d51",
    "jade": "#619485",
    "amber": "#b68762",
    "inside": "#4b8573",
    "ink": "#283430",
    "grid": "#cbc9b8",
}


def draw(output: Path) -> None:
    out = Image.new("RGB", (1500, 1000), "#f3eee4")
    line = ImageDraw.Draw(out)
    big = ImageFont.truetype("DejaVuSans-Bold.ttf", 35)
    small = ImageFont.truetype("DejaVuSans.ttf", 18)
    normal = ImageFont.truetype("DejaVuSans.ttf", 23)
    head = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)

    def text(x: float, y: float, content: str, font: ImageFont.FreeTypeFont) -> None:
        line.text((x, y), content, font=font, fill=COLORS["ink"])

    text(57, 28, "Pattern stand balance", big)
    text(58, 76, "Private metric development · 1 chart unit is 100 mm", normal)
    text(56, 139, "Blind recesses cover plan", head)
    text(765, 139, "Gravity projection and support triangles", head)
    x0, y0, k = 76, 731, 48

    def xy(x: float, y: float) -> tuple[float, float]:
        return x0 + k * x, y0 - k * y

    body = [(0, 0), (12, 0), (12, 10), (0, 10)]
    line.polygon([xy(*v) for v in body], fill="#e4d5b9", outline=COLORS["ink"], width=2)
    for i in range(1, 12):
        line.line([xy(i, 0), xy(i, 10)], fill=COLORS["grid"])
    for i in range(1, 10):
        line.line([xy(0, i), xy(12, i)], fill=COLORS["grid"])
    jade = inset_outline(DATA["jade_outer"], DATA["jade_inset"])
    line.polygon(
        [xy(*q) for q in jade], fill=COLORS["jade"], outline=COLORS["ink"], width=2
    )
    a, b, c, e = DATA["amber_pocket"]
    line.rectangle(
        [xy(a, e), xy(b, c)], fill=COLORS["amber"], outline=COLORS["ink"], width=2
    )
    line.text(
        xy(2.02, 4.12),
        "350 mm\ndeep",
        font=small,
        anchor="mm",
        align="center",
        fill="white",
    )
    line.text(xy(8.57, 7.45), "285 mm deep", font=small, anchor="mm", fill="white")
    text(72, 778, "Original prism. 1.20 × 1.00 × 0.40 m.", normal)
    text(72, 818, "Subtract both recesses with their actual volumes.", normal)
    text(72, 860, "The omitted corner of the jade cover is solid.", normal)
    s = 28
    report = audit("base")
    centroid = report["gravity_intercept"]
    for index, (name, pts) in enumerate(DATA["supports"].items()):
        row, col = divmod(index, 2)
        ox, oy = 790 + col * 348, 485 + row * 375

        def place(x: float, y: float) -> tuple[float, float]:
            return ox + s * x, oy - s * y

        line.polygon(
            [place(*q) for q in body], fill="#e8e7d8", outline=COLORS["grid"], width=1
        )
        color = COLORS["inside"] if name in report["answer"] else COLORS["outside"]
        hull = [place(*p) for p in pts]
        line.polygon(hull, fill=color)
        for u, v in hull:
            line.ellipse(
                (u - 5, v - 5, u + 5, v + 5),
                fill=COLORS["ink"],
                outline="white",
                width=2,
            )
        u, v = place(*centroid)
        line.ellipse(
            (u - 6, v - 6, u + 6, v + 6), fill="#252d7b", outline="white", width=2
        )
        u, v = place(6, 5)
        line.line((u - 5, v, u + 5, v), fill="#9b6538", width=2)
        line.line((u, v - 5, u, v + 5), fill="#9b6538", width=2)
        text(ox, oy + 15, f"Stand {name}", head)
    text(776, 934, "●  Gravity intercept     +  Original uncut center", small)
    output.parent.mkdir(parents=True, exist_ok=True)
    out.save(output)


if __name__ == "__main__":
    draw(ROOT / "metric-plan.png")
