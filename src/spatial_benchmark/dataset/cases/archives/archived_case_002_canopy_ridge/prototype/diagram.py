"""Draw the canopy section and the camera/evidence plan from the case geometry."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record
from spatial_benchmark.dataset.cases.archives.archived_case_002_canopy_ridge.layout import (
    intersection,
)


def draw_text(case: CaseDefinition, layout: Record, output: Path) -> None:
    image = Image.new("RGB", (1280, 655), "#f8f6ed")
    pen = ImageDraw.Draw(image)
    ink, teal, accent = "#263837", "#21716d", "#ad4325"
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    body = ImageFont.truetype("DejaVuSans.ttf", 16)
    pen.text((44, 32), case.title, font=title, fill=ink)
    pen.text((44, 84), "Plan of the two source views", font=body, fill=ink)
    pen.text(
        (668, 84), "Transverse section through the paving pads", font=body, fill=ink
    )

    def plan(x: float, y: float) -> tuple[float, float]:
        return 321 + x * 31, 299 - y * 22.5

    def section(x: float, z: float) -> tuple[float, float]:
        return 954 + x * 42, 510 - z * 58

    eave_left, eave_right = layout["eaves_m"]
    depth, eave_z = layout["roof_length_m"], layout["eave_height_m"]
    ridge_x, ridge_z = map(float, intersection(tuple(layout["slopes"]["base"])))
    half = layout["pad_half_width_m"]
    front, back = layout["pad_length_limits_m"]
    pen.rectangle(
        (*plan(eave_left, depth), *plan(eave_right, 0)),
        fill="#e1eee8",
        outline=teal,
        width=2,
    )
    for letter, x in layout["pad_centers_m"].items():
        fill = "#eed78d" if x - half <= ridge_x <= x + half else "#fff8e7"
        pen.rectangle(
            (*plan(x - half, back), *plan(x + half, front)),
            fill=fill,
            outline="#8e846a",
        )
        pen.text(plan(x, 1.35), letter, font=body, fill=ink, anchor="mm")
        pen.rectangle(
            (*section(x - half, 0.11), *section(x + half, -0.02)),
            fill=fill,
            outline="#8e846a",
        )
        pen.text(section(x, -0.43), letter, font=body, fill=ink, anchor="mm")
    pen.line([plan(ridge_x, 0), plan(ridge_x, depth)], fill=accent, width=3)
    lo, hi = layout["header_bounds_m"]
    pen.rectangle(
        (*plan(lo[0], hi[1]), *plan(hi[0], lo[1])),
        fill="#c7af8e",
        outline="#8e846a",
        width=2,
    )
    pen.text(plan(0, -1.7), "Opaque entry marquee", font=body, fill=ink, anchor="mm")
    for view in case.source_views:
        x, y = plan(*view.eye[:2])
        pen.line([(x, y), plan(*view.look_at[:2])], fill="#71888a", width=1)
        pen.ellipse((x - 6, y - 6, x + 6, y + 6), fill=teal)
        pen.text((x, y + 16), f"Image {view.id}", font=body, fill=ink, anchor="mt")
    pen.line(
        [section(eave_left - 0.3, 0), section(eave_right + 0.3, 0)], fill=ink, width=2
    )
    for eave in layout["eaves_m"]:
        pen.line([section(eave, 0), section(eave, eave_z)], fill="#71888a", width=3)
    pen.line(
        [
            section(eave_left, eave_z),
            section(ridge_x, ridge_z),
            section(eave_right, eave_z),
        ],
        fill=teal,
        width=4,
    )
    for i in range(17):
        pen.line(
            [section(ridge_x, i * 0.32 + 0.17), section(ridge_x, i * 0.32 + 0.34)],
            fill=accent,
            width=2,
        )
    pen.text(
        section(ridge_x, ridge_z + 0.33),
        "Hidden ridge",
        font=body,
        fill=accent,
        anchor="mm",
    )
    output.mkdir(parents=True, exist_ok=True)
    image.save(output / "text-prototype.png")
