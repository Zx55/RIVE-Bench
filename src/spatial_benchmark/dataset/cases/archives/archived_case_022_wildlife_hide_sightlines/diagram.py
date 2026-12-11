"""Private plan and elevations for the seven-view authoring review."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.layout import (
    BASE,
    COLORS,
    LENS_TAGS,
    actual_survey_point,
    ray_at_y,
)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COLOR = (41, 52, 49)


def draw_plan(output: Path) -> None:
    canvas = Image.new("RGB", (1420, 830), (243, 239, 224))
    draw = ImageDraw.Draw(canvas)
    draw.text(
        (32, 20),
        "Wildlife blind · private geometry and image roles",
        font=ImageFont.truetype(BOLD, 30),
        fill=COLOR,
    )
    font = ImageFont.truetype(FONT, 17)
    bold = ImageFont.truetype(BOLD, 18)

    def plan(x: float, y: float) -> tuple[int, int]:
        return round(322 + x * 48), round(710 - y * 45)

    for h in range(-1, 14):
        draw.line((plan(-5.65, h), plan(5.65, h)), fill=(213, 207, 188), width=1)
    for w in range(-5, 6):
        draw.line((plan(w, -1.0), plan(w, 13.4)), fill=(213, 207, 188), width=1)
    for x in (-4, 4):
        draw.line((plan(x, -1.0), plan(x, 13.4)), fill=(115, 138, 124), width=3)
        sx, sy = plan(x, 7.36)
        draw.ellipse(
            (sx - 4, sy - 4, sx + 4, sy + 4), fill=(244, 245, 235), outline=COLOR
        )
    draw.rectangle(
        (plan(-2.02, 13.65), plan(2.05, 10.28)), outline=(124, 139, 126), width=2
    )
    draw.text(plan(2.14, 12.1), "Canopy hides bead", font=font, fill=COLOR)

    for role, face in (("first", BASE.front), ("second", BASE.rear)):
        y0, y1, near, far = face
        for k, mouth, y in ((0, near, y0), (1, far, y1)):
            a, b, _, _ = mouth
            weight = 5 if k else 2
            draw.line((plan(-4.0, y), plan(a, y)), fill=(111, 81, 53), width=weight)
            draw.line((plan(b, y), plan(4.0, y)), fill=(111, 81, 53), width=weight)
        draw.text(plan(4.13, y0 + 0.16), role, font=font, fill=COLOR)

    tx, ty, _ = BASE.target
    for i in (1, 2):
        a, b = BASE.frame(i)
        pa, pb = plan(*a), plan(*b)
        draw.line((pa, pb), fill=(130, 105, 73) if i == 1 else (82, 132, 112), width=8)
        for (px, py), color in ((pa, (217, 175, 96)), (pb, (83, 154, 150))):
            draw.ellipse((px - 4, py - 4, px + 4, py + 4), fill=color, outline=COLOR)
        x, y = actual_survey_point(BASE, i)
        draw.line((plan(x, y), plan(tx, ty)), fill=(168, 79, 43), width=3)
        draw.text(plan(x - 0.19, y - 0.35), str(i), font=bold, fill=COLOR)
    x, y = plan(tx, ty)
    draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(226, 135, 47), outline=COLOR)

    for label, a in zip("ABCD", BASE.stations, strict=True):
        x, y, _ = a
        start = plan(x, y)
        shown = label.lower() + " · " + LENS_TAGS[label]
        end = plan(tx, ty)
        draw.line((start, end), fill=COLORS[label], width=3)
        vx, vy = start
        draw.ellipse(
            (vx - 5, vy - 5, vx + 5, vy + 5), fill=COLORS[label], outline=COLOR
        )
        draw.text((vx - 28, vy + 10), shown, font=font, fill=COLOR)

    explain = [
        (
            "1–3 · reconstruct the bead",
            "One apparent horizontal displacement per side window. The plan fixes the two installed frame positions and their normals. Matching the surveyed baseline also fixes height from the level deck.",
        ),
        (
            "4–5 · register the sight centers",
            "The overhead plan gives station depth and both faces of each timber divider. The elevation gives actual ring heights and keeps the repeated x coordinates signed.",
        ),
        (
            "6 · first bevel",
            "Fern clears the front opening, then hits the raised inner sill. Actual position at the inner edge is 1.687 m high; the sill starts at 1.900 m.",
        ),
        (
            "7 · second bevel",
            "Owl clears the front opening, then reaches 1.247 m right of deck center at the back face. The back opening ends at 0.970 m.",
        ),
    ]
    trim = ImageFont.truetype(FONT, 18)
    for index, (title, paragraph) in enumerate(explain):
        sx, sy = 655, 100 + index * 172
        draw.rounded_rectangle(
            (sx - 15, sy - 13, 1388, sy + 130), radius=10, fill=(231, 228, 210)
        )
        draw.text((sx, sy), title, font=bold, fill=COLOR)
        words = paragraph.split()
        lines = [""]
        for word in words:
            candidate = (lines[-1] + " " + word).strip()
            if draw.textlength(candidate, font=trim) > 695:
                lines.append(word)
            else:
                lines[-1] = candidate
        draw.multiline_text(
            (sx, sy + 29), "\n".join(lines), font=trim, fill=COLOR, spacing=7
        )

    assert ray_at_y(BASE.stations[0], BASE.target, BASE.front[1])[1] < BASE.front[3][2]
    assert ray_at_y(BASE.stations[3], BASE.target, BASE.rear[1])[0] > BASE.rear[3][1]
    output.mkdir(parents=True, exist_ok=True)
    canvas.save(output / "private-plan.png")
