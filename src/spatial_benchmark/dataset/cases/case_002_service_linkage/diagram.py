"""Render the private plan from the same immutable case geometry."""

from pathlib import Path

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.authoring.spec import Record


def draw(layout: Record, path: Path) -> None:
    primary = layout["worlds"]["base"]
    base = primary["world"]
    img = Image.new("RGB", (1024, 800), (242, 243, 236))
    pen = ImageDraw.Draw(img)

    def px(point: tuple[float, float]) -> tuple[float, float]:
        return 260 + point[0] * 0.87, 470 - point[1] * 0.87

    x, y = primary["selected_elbow_mm"]
    x0, x1, y0, y1 = primary["swept_rectangle_mm"]
    pen.rectangle(
        (*px((x0, y1)), *px((x1, y0))),
        fill=(190, 219, 180),
        outline=(48, 105, 54),
        width=3,
    )
    pen.line(
        [px((0, 0)), px((x, y)), px((base["pin_span"], 0))],
        fill=(52, 110, 139),
        width=4,
    )
    pen.line(
        [px((0, 0)), px((x, -y)), px((base["pin_span"], 0))],
        fill=(145, 112, 156),
        width=3,
    )
    for center, color in zip(
        primary["pucks_docked_mm"],
        ("#af4643", "#4e7fbc", "#cf8d32", "#428259"),
        strict=True,
    ):
        u, v = px(center)
        pen.ellipse(
            (u - 16, v - 16, u + 16, v + 16), fill=color, outline="#253337", width=2
        )
    pen.text((45, 42), "Case 026 / Private survey plan", fill="#223344", font_size=30)
    pen.text(
        (48, 735),
        "Both locus intersections, registered stroke envelope and witness pucks.",
        fill="#223344",
        font_size=18,
    )
    path.mkdir(parents=True, exist_ok=True)
    img.save(path / "text-prototype.png")
