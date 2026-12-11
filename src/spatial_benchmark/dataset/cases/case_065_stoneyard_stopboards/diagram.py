"""Private text-stage chart of the authored wet-set tests."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .geometry import OPTIONS, WORLD


def diagram(output: Path) -> None:
    image = Image.new("RGB", (1420, 830), (236, 231, 215))
    d = ImageDraw.Draw(image)
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    title = ImageFont.truetype(path, 38)
    body = ImageFont.truetype(path, 26)
    tiny = ImageFont.truetype(path, 21)
    ink = (38, 52, 48)
    d.text(
        (710, 68),
        "Constant-head basin closure tests",
        font=title,
        fill=ink,
        anchor="mm",
    )
    w = WORLD["base"]
    point = {
        "J": (320, 385),
        "K": (560, 385),
        "L": (800, 385),
        "R": (1044, 385),
        "B": (320, 199),
    }
    for r in w.routes():
        a, b = point[r.u], point[r.v]
        c = (int((a[0] + b[0]) / 2), int((a[1] + b[1]) / 2))
        if len(r.label) > 1:
            vertices = [a, (a[0], 494), (b[0], 494), b]
            d.line(vertices, fill=(109, 131, 103), width=7, joint="curve")
            d.text(
                (c[0], 526),
                f"{r.label}  {r.crest_cm} cm",
                font=tiny,
                fill=ink,
                anchor="mm",
            )
        else:
            d.line((a, b), fill=(58, 74, 69), width=10)
            d.text(
                (c[0] + (78 if c[0] == a[0] else 0), c[1] - 21),
                r.label,
                font=body,
                fill=ink,
                anchor="mm",
            )
    for k, (x, y) in point.items():
        color = {"R": (150, 64, 49), "B": (55, 107, 141)}.get(k, (105, 128, 100))
        d.rounded_rectangle(
            (x - 45, y - 28, x + 45, y + 28), 10, fill=color, outline=ink, width=3
        )
        d.text((x, y), k, font=body, fill="white", anchor="mm")
    d.text(
        (712, 600),
        "Feed J at 88 cm. Remove one marked channel at a time.",
        font=body,
        fill=ink,
        anchor="mm",
    )
    for i, k in enumerate(OPTIONS):
        wet = w.wet(k)
        word = (
            "blue stays fed and red dry"
            if "B" in wet and "R" not in wet
            else "wet: " + ", ".join(sorted(wet))
        )
        d.text(
            (301 + (i % 2) * 520, 670 + (i // 2) * 57),
            f"{k}   {word}",
            font=body,
            fill=ink,
            anchor="lm",
        )
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)
