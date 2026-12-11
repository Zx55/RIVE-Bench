"""Draw a private metric scene review from the precise render layout."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import brass_segments, summarize, upright_segments

PALETTE = {
    "lower": "#b08236",
    "upper": "#d1a35c",
    "coral": "#c54d38",
    "teal": "#288a76",
    "gray_x": "#5e6562",
    "gray_y": "#525957",
}


def draw(case: CaseDefinition, layout: Record, root: Path) -> None:
    node = layout["worlds"]["base"]
    picture = Image.new("RGB", (1530, 680), "#f6f3e8")
    pen = ImageDraw.Draw(picture)
    pen.text(
        (22, 20), f"{case.title} · private world charts", fill="#44372c", font_size=34
    )
    pen.text(
        (22, 67),
        f"One grid step is {layout['unit_mm']} mm.",
        fill="#69594a",
        font_size=21,
    )
    groups = {k: brass_segments(x) for k, x in node["brass"].items()} | {
        k: upright_segments(x) for k, x in node["hoops"].items()
    }
    for i, (h, v, title) in enumerate(
        ((0, 1, "OVERHEAD · x/y"), (0, 2, "ELEVATION · x/z"), (1, 2, "END-ON · y/z"))
    ):
        x0, y0 = 253 + 510 * i, 455
        dx = 25
        dy = 25 if v == 1 else 38
        pen.text((x0 - 219, 117), title, fill="#44372c", font_size=23)
        pen.rectangle((x0 - 230, 155, x0 + 229, 638), fill="#eee9d9", outline="#bcb5a2")
        for p in range(-9, 10):
            x = x0 + p * dx
            pen.line((x, 155, x, 638), fill="#dcd6c7")
        for q in range(-7, 8):
            y = y0 - q * dy
            if 155 < y < 638:
                pen.line((x0 - 230, y, x0 + 229, y), fill="#dcd6c7")
        for name, segments in groups.items():
            for a, b in segments:
                pos = (x0 + a[h] * dx, y0 - a[v] * dy, x0 + b[h] * dx, y0 - b[v] * dy)
                pen.line(pos, fill=PALETTE[name], width=5)
            if name in node["hoops"] and i == 0:
                a = segments[0][0]
                pen.text(
                    (x0 + a[h] * dx + 7, y0 - a[v] * dy - 16),
                    node["hoops"][name]["tag"],
                    fill=PALETTE[name],
                    font_size=19,
                )
    outcome = summarize(node)
    pen.text(
        (23, 650),
        f"Lower ribbon rail. Direct link {outcome['answer']}. This chart and all exact coordinates remain private.",
        fill="#69594a",
        font_size=17,
    )
    root.mkdir(parents=True, exist_ok=True)
    picture.save(root / "world-review.png")
