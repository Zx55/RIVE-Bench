"""Draw the four exact angular developments for the private text stage."""

from math import cos, sin, tau
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .geometry import DETENTS, KEYS, ORDER, WORLDS


def draw_development(output: Path) -> None:
    image = Image.new("RGB", (1480, 780), (245, 240, 225))
    canvas = ImageDraw.Draw(image)
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    title = ImageFont.truetype(font, 40)
    label = ImageFont.truetype(font, 23)
    dark = (34, 43, 44)
    canvas.text(
        (740, 55), "Canopy hub stock development", fill=dark, font=title, anchor="mm"
    )
    canvas.text(
        (740, 115),
        "The gold start precedes blue at 7 and pink at 25 clockwise detents",
        fill=dark,
        font=label,
        anchor="mm",
    )
    world = WORLDS["base"]
    for i, hub in enumerate(ORDER):
        x, y = 201 + i * 358, 424
        r = 148
        canvas.ellipse(
            (x - r, y - r, x + r, y + r), (229, 222, 204), (153, 146, 130), 2
        )
        cursor = 0
        rgb = [(179, 107, 57), (62, 137, 115)]
        for side, stock in enumerate(
            (world.front[i], tuple(reversed(world.rear[KEYS.index(world.paired[i])])))
        ):
            for pitch in stock:
                segments = range(cursor * 8, (cursor + pitch) * 8 + 1)
                edge = [
                    (x + r * cos(tau * h / 256), y + r * sin(tau * h / 256))
                    for h in segments
                ]
                canvas.polygon([(x, y), *edge], rgb[side], (232, 221, 183), 2)
                angle = tau * (cursor + pitch / 2) / DETENTS
                canvas.text(
                    (x + 112 * cos(angle), y + 112 * sin(angle)),
                    str(pitch),
                    font=label,
                    fill="white",
                    anchor="mm",
                )
                cursor += pitch
        for index, color in zip(
            (0, *world.template),
            ((222, 172, 26), (38, 84, 215), (229, 69, 134)),
            strict=True,
        ):
            angle = tau * index / DETENTS
            edge = (x + r * cos(angle), y + r * sin(angle))
            canvas.line(((x, y), edge), fill=color, width=5)
        canvas.text(
            (x, 651),
            f"{hub}   seams {world.seams(i)}\n          {cursor} of {DETENTS} detents",
            fill=dark,
            font=label,
            anchor="mm",
        )
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)
