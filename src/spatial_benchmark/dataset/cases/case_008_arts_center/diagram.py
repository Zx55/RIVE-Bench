"""Draw the authored circulation in plan and retain its three exact elevations."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.case_008_arts_center.layout import FACADE_Y, TER_X


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    world = layout["worlds"]["base"]
    canvas = Image.new("RGB", (1180, 860), "#f8f6ef")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 29)
    body = ImageFont.truetype("DejaVuSans.ttf", 17)
    draw.text((40, 30), case.title, font=title, fill="#283d43")
    draw.text(
        (40, 72),
        "Private circulation plan · labelled level changes in brick courses",
        fill="#283d43",
        font=body,
    )

    def px(x: float, y: float) -> tuple[float, float]:
        return 80 + (x + 22) * 16, 785 - (y + 18) * 14

    roles = (
        ((-5.6, -10.3), (5.8, 2.18), "Approach hall"),
        ((-7.05, -16.1), (7.05, 2.18), "Split exhibition gallery"),
        ((-5.6, -10.3), (5.8, 2.18), "Return stair hall"),
    )
    for (x, y, _), ((x0, y0), (x1, y1), name) in zip(
        world["room_origins"], roles, strict=True
    ):
        draw.rectangle(
            (*px(x + x0, y + y1), *px(x + x1, y + y0)),
            fill="#e8e3d5",
            outline="#61635c",
            width=2,
        )
        draw.text(
            px(x, (y + y0 + y + y1) / 2), name, font=body, fill="#283d43", anchor="mm"
        )
    draw.line((px(-25, FACADE_Y), px(25, FACADE_Y)), fill="#9a4a3f", width=7)
    for index, (x, (floor, top)) in enumerate(
        zip(TER_X, world["terrace_bounds"], strict=True)
    ):
        alpha, beta = px(x - 1.5, FACADE_Y + 1.60), px(x + 1.5, FACADE_Y)
        draw.rectangle((*alpha, *beta), fill="#6c91a1")
        draw.text(
            px(x, FACADE_Y + 3.2),
            f"Bay {index + 1}  {floor}–{top}",
            font=body,
            fill="#28464d",
            anchor="mm",
        )
    colors = ("#927248", "#476d84", "#3a7b61")
    for run, color in zip(world["level_passages"], colors, strict=True):
        draw.line([px(x, y) for x, y, _ in run], fill=color, width=4)
    for (x, y, z), color in zip(
        (p[-1] for p in world["level_passages"]), colors, strict=True
    ):
        a, b = px(x, y)
        draw.ellipse((a - 5, b - 5, a + 5, b + 5), fill=color)
        draw.text((a + 11, b - 11), f"z = {round(z / 0.18)}", font=body, fill=color)
    draw.text(
        (40, 823),
        "Routes are projected to plan. Apparent overlaps can be on different levels.",
        font=body,
        fill="#283d43",
    )
    output.mkdir(parents=True, exist_ok=True)
    canvas.save(output / "text-prototype.png")
