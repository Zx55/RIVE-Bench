"""Private plan and displacement dimensions authored from the stable layout."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record


def diagram(_case: CaseDefinition, layout: Record, path: Path) -> None:
    img = Image.new("RGB", (1280, 760), "#f2eee1")
    d = ImageDraw.Draw(img)
    title = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30
    )
    regular = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 21)
    d.text(
        (40, 27), "Planter dip test · private source plan", fill="#273632", font=title
    )
    base = layout["worlds"]["base"]
    length, depth = base["tank_inside_spans_mm"]
    paver_length, paver_height = base["paver_front_dimensions_mm"]
    thickness, denominator = base["checks"]["stone_depth_mm"]
    left, front = layout["stone_placement_mm"]
    x, y = 70, 140
    d.rectangle(
        (x, y, x + length, y + depth), fill="#759894", outline="#405951", width=4
    )
    d.rectangle(
        (
            x + left,
            y + front,
            x + left + paver_length,
            y + front + thickness / denominator,
        ),
        fill="#c0a676",
    )
    d.text((x + 107, y + 71), "Later submerged position", fill="#473c29", font=regular)
    before, after = base["water_levels_mm"]
    d.text(
        (74, 470),
        f"Water rises from {before} mm to {after} mm in the fixed glass.",
        fill="#273632",
        font=regular,
    )
    d.text(
        (74, 523),
        f"The separate square-on face reads {paver_length} × {paver_height} mm.",
        fill="#273632",
        font=regular,
    )
    d.text(
        (74, 576),
        f"The hidden perpendicular span is {thickness / denominator:g} mm.",
        fill="#273632",
        font=regular,
    )
    d.text((725, 104), "Setup board and nearest center", fill="#273632", font=regular)
    d.rectangle((728, 167, 1140, 564), fill="#bc9a65", outline="#8a6a43", width=2)
    d.rectangle((728, 167, 760, 564), fill="#745840")
    y = 359
    d.line((760, y, 1140, y), fill="#776249", width=2)
    for label, offset in zip("ABCD", base["socket_center_offsets_mm"], strict=True):
        x = 760 + offset * 2
        d.ellipse(
            (x - 16, y - 16, x + 16, y + 16), fill="#76907d", outline="#42534b", width=2
        )
        d.text((x, y + 32), label, font=regular, fill="#313830", anchor="mt")
    x = 760 + thickness / denominator
    d.line((x, y - 80, x, y - 15), fill="#9b4939", width=5)
    d.text((x, y - 90), "Footprint center", font=regular, fill="#9b4939", anchor="mb")
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
