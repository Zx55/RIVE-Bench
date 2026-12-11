"""Draw the private planar developments of the two shortest pier circuits."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .geometry import LAYOUT, compute


PALETTE = {
    "paper": "#f3efe6",
    "ink": "#222725",
    "seam": "#737e76",
    "stone": "#dfd8c6",
    "strip": "#c8cfbb",
    "yes": "#4f8773",
    "no": "#b6ae92",
    "blue": "#2456a2",
    "red": "#aa4230",
    "line": "#2e4342",
}


def draw(output: Path, _layout: dict[str, object]) -> None:
    result = compute({})
    w, d, h = (float(LAYOUT[k]) for k in ("width", "depth", "height"))
    paper = Image.new("RGB", (1500, 940), PALETTE["paper"])
    canvas = ImageDraw.Draw(paper)
    font = ImageFont.truetype("DejaVuSans.ttf", 21)
    font_small = ImageFont.truetype("DejaVuSans.ttf", 17)
    font_heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 26)
    font_title = ImageFont.truetype("DejaVuSans-Bold.ttf", 36)

    canvas.text((54, 32), "Pier surface tape", font=font_title, fill=PALETTE["ink"])
    canvas.text(
        (55, 85),
        "Two realizable straight routes after unfolding adjacent faces. Dimensions in 150 mm units.",
        font=font,
        fill=PALETTE["ink"],
    )
    canvas.text(
        (55, 145), "Shortest over the crest", font=font_heading, fill=PALETTE["ink"]
    )
    canvas.text(
        (800, 145),
        "Shortest around an upright end",
        font=font_heading,
        fill=PALETTE["ink"],
    )

    def net(
        heading_x: int,
        origin_x: float,
        origin_y: float,
        amount: float,
        rectangles: list[tuple[str, tuple[float, float, float, float]]],
        route: dict[str, object],
    ) -> None:
        def pixel(x: float, z: float) -> tuple[float, float]:
            return origin_x + amount * x, origin_y - amount * z

        def panel(box: tuple[float, float, float, float], fill: str) -> None:
            x, X, z, Z = box
            canvas.rectangle(
                [pixel(x, Z), pixel(X, z)],
                fill=PALETTE[fill],
                outline=PALETTE["seam"],
                width=2,
            )

        for label, (x, X, z, Z) in rectangles:
            panel((x, X, z, Z), "strip" if label in ("Crest", "Left end") else "stone")
            canvas.text(
                pixel((x + X) / 2, (z + Z) / 2),
                label,
                font=font_small,
                anchor="mm",
                fill=PALETTE["ink"],
            )

        for label, box in result["patches"].items():
            a, b, c, e = box
            crossed = label in result["answer"] if heading_x == 55 else label == "B"
            panel((a, b, c, e), "yes" if crossed else "no")
            canvas.text(
                pixel((a + b) / 2, (c + e) / 2),
                label,
                font=font_small,
                anchor="mm",
                fill=PALETTE["ink"],
            )

        p, q = [pixel(*map(float, route[k])) for k in ("start", "end")]
        canvas.line([p, q], fill=PALETTE["line"], width=4)
        for (x, z), color in ((p, "blue"), (q, "red")):
            canvas.ellipse(
                [x - 7, z - 7, x + 7, z + 7],
                fill=PALETTE[color],
                outline="white",
                width=2,
            )
        length = float(route["length_sq"]) ** 0.5
        caption = "Crosses A, C and D" if heading_x == 55 else "Crosses B"
        label_y = 850 if heading_x == 55 else 500
        canvas.text(
            (heading_x, label_y),
            f"{length:.3f} units. {caption}.",
            font=font,
            fill=PALETTE["ink"],
        )

    net(
        55,
        55,
        810,
        31,
        [
            ("Front", (0, w, 0, h)),
            ("Crest", (0, w, h, h + d)),
            ("Rear", (0, w, h + d, 2 * h + d)),
        ],
        result["winner"],
    )
    net(
        800,
        1137,
        468,
        19,
        [
            ("Rear", (-w - d, -d, 0, h)),
            ("Left end", (-d, 0, 0, h)),
            ("Front", (0, w, 0, h)),
        ],
        result["runner_up"],
    )
    canvas.multiline_text(
        (800, 560),
        "The tape must stay on the four sides or the crest.\n"
        "The square and round keys register the opposite facades.\n"
        "Red measures 5.5 courses from its photo’s left edge and\n"
        "8.5 courses from the shared end in the front chart.\n\n"
        "Blue at (4.00, 2.70)\nRed at (8.50, 5.40)\n"
        "Width 14.00, depth 3.00, height 8.00",
        spacing=7,
        font=font,
        fill=PALETTE["ink"],
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    paper.save(output)
