"""Draw the scene diagram from the authored geometry."""

from PIL import ImageDraw

from spatial_benchmark.dataset.cases.case_039_workbench_fit import layout as s
from spatial_benchmark.dataset.authoring.diagram import BLUE, GREEN, RED


def diagram(draw: ImageDraw.ImageDraw, twin: bool, left: int) -> None:
    x, y = left + 46, 200
    scale = 154
    back = y + 202 - scale * s.usable_depth(twin)
    draw.rectangle((x + 28, y + 38, x + 217, y + 203), outline=BLUE, width=4)
    draw.line((x + 28, back, x + 218, back), fill=RED, width=7)
    draw.rectangle(
        (x + 77, y + 202 - scale * s.BIN[1], x + 166, y + 202),
        outline=GREEN,
        width=6,
    )
