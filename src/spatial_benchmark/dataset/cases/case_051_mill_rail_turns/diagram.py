"""Draw the matched corner comparison and bottleneck curves for private review."""

from math import cos, pi, sin
from pathlib import Path
from math import degrees

from PIL import Image, ImageDraw, ImageFont

from .geometry import DATA, value


def draw(output: Path) -> None:
    image = Image.new("RGB", (1480, 1020), "#f3eee3")
    d = ImageDraw.Draw(image)
    t = ImageFont.truetype("DejaVuSans-Bold.ttf", 36)
    h = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)
    p = ImageFont.truetype("DejaVuSans.ttf", 18)
    ink = "#232c28"
    d.text((55, 35), "Mill rail turns", font=t, fill=ink)
    d.text(
        (56, 88),
        "Paired lane shape and minimum available axis length while rotating",
        font=p,
        fill=ink,
    )

    def panel(x: int, y: int, label: str) -> None:
        model = DATA["guides"][label]
        a, b = model["widths"]
        c = model["clip"]
        color = "#9b503c" if label == "B" else "#2d7665"
        d.text(
            (x, y),
            f"Turn {label} · {'Square nose' if label == 'B' else 'Clipped nose'}",
            font=h,
            fill=ink,
        )

        def chart(u: float, v: float) -> tuple[float, float]:
            return x + 294 + 57 * u, y + 205 - 57 * v

        poly = [(a, -2.3), (a, b), (-3.45, b), (-3.45, 0), (-c, 0), (0, -c), (0, -2.3)]
        d.polygon([chart(*q) for q in poly], fill="#bfcfc1")
        d.line([chart(a, -2.3), chart(a, b), chart(-3.45, b)], fill="#64615a", width=5)
        d.line(
            [chart(-3.45, 0), chart(-c, 0), chart(0, -c), chart(0, -2.3)],
            fill="#64615a",
            width=5,
        )
        theta = pi * 63 / 180
        cs, sn = cos(theta), sin(theta)
        k = -c * min(cs, sn)
        s, m = (k - b * cs) / sn, (k - a * sn) / cs
        continuous = value(a, b, c, theta)
        left = chart(s, b)
        right = chart(a, m)
        mid = ((left[0] + right[0]) / 2, (left[1] + right[1]) / 2)
        rod = 4.4 * 57 / 2
        endpoints = [(mid[0] + n * rod * cs, mid[1] + n * rod * sn) for n in (-1, 1)]
        d.line(endpoints, fill=color, width=5)
        for u, v in endpoints:
            d.ellipse((u - 5, v - 5, u + 5, v + 5), fill=color)
        d.text(
            (x, y + 360),
            f"Widths {a:.2f} m and {b:.2f} m. At {degrees(theta):.0f}°, span {continuous:.2f} m.",
            font=p,
            fill=ink,
        )

    panel(62, 135, "B")
    panel(795, 135, "C")
    d.text(
        (55, 583), "Available axis length by clockwise orientation", font=h, fill=ink
    )
    colors = {"A": "#4b7063", "B": "#a6543c", "C": "#2a678d", "D": "#936837"}
    left, right, top, bottom = 105, 1335, 642, 937

    def chart(theta: float, metric: float) -> tuple[float, float]:
        return left + (right - left) * (theta - 12) / 68, bottom - (bottom - top) * (
            metric - 3.6
        ) / 2.5

    for y in (4, 4.4, 4.8, 5.2, 5.6, 6):
        a, b = chart(12, y), chart(80, y)
        d.line([a, b], fill="#c8c6b8" if y != 4.4 else "#aaa793", width=2)
        d.text((49, a[1] - 12), f"{y:.1f}", font=p, fill=ink)
    for theta in (15, 30, 45, 60, 75):
        a, b = chart(theta, 3.6), chart(theta, 6.1)
        d.line([a, b], fill="#d4cec0", width=1)
        d.text((a[0] - 12, bottom + 14), f"{theta}°", font=p, fill=ink)
    for key, model in DATA["guides"].items():
        points = []
        for i in range(120, 801):
            theta = i / 10
            out = value(*model["widths"], model["clip"], theta * pi / 180)
            if out > 6.1:
                if len(points) > 1:
                    d.line(points, fill=colors[key], width=4)
                points = []
            else:
                points.append(chart(theta, out))
        if len(points) > 1:
            d.line(points, fill=colors[key], width=4)
    for i, key in enumerate("ABCD"):
        d.text((1375, 663 + 48 * i), key, font=h, fill=colors[key])
    d.text((1350, 815), "4.40 m", font=p, fill=ink)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)
