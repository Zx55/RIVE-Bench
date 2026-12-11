"""Physical survey hardware shared by the calibrated optical experiments."""

from typing import Literal, Self

from .room_survey import BRASS, IVORY, RUST, STEEL, TEAL, WOOD, Survey
from .survey_exhibit.exhibit import Color, Plate
from .workshop_fixture.marking import COLORS

SHADOW = (64, 64, 70)
SILVER = (170, 207, 222)
LIGHT = (232, 190, 85)
GLASS = (93, 158, 174)
WATER = (67, 135, 163)


class OpticalSurvey(Survey):
    """Build a readable plan or section with independent endpoint metrology."""

    def __init__(
        self: Self,
        title: str,
        bounds: tuple[int, int, int, int],
        *,
        x_ticks: int = 1,
        y_ticks: int = 1,
        theme: str = "limestone",
    ) -> None:
        super().__init__(title, bounds, theme=theme)
        self.ticks = x_ticks, y_ticks
        self.axis(
            "x", bounds[0] * x_ticks, bounds[1] * x_ticks, values_per_tick=x_ticks
        )
        self.axis(
            "y", bounds[2] * y_ticks, bounds[3] * y_ticks, values_per_tick=y_ticks
        )
        self.text(
            (self.cx, self.y1 + 0.36 / self.scale),
            title,
            size=0.27,
            z=0.43,
        )

    def witness(
        self: Self,
        name: str,
        xy: tuple[int, int],
        *,
        x: str | None = None,
        y: str | None = None,
        color: Color = IVORY,
        label: str | None = None,
        offset: tuple[float, float] = (0.22, 0.27),
        z: float = 0.69,
    ) -> None:
        nx, ny = self.ticks
        self.mark(
            name,
            (xy[0] / nx, xy[1] / ny),
            color=color,
            label=label,
            label_offset=offset,
            z=z,
        )
        if x:
            self.read(x, name, "x", xy[0], ticks=nx)
        if y:
            self.read(y, name, "y", xy[1], ticks=ny)

    def rail(
        self: Self,
        a: tuple[float, float],
        b: tuple[float, float],
        color: Color,
        *,
        width: float = 0.16,
        flush: bool = False,
    ) -> None:
        nx, ny = self.ticks
        super().segment(
            (a[0] / nx, a[1] / ny),
            (b[0] / nx, b[1] / ny),
            color,
            width=width,
            height=0.44,
            flush=flush,
        )

    def interval(
        self: Self,
        name: str,
        lo: int,
        hi: int,
        fixed: int,
        *,
        axis: str,
        color: Color,
        label: str | None = None,
        flush: bool = False,
    ) -> None:
        a, b = ((lo, fixed), (hi, fixed)) if axis == "x" else ((fixed, lo), (fixed, hi))
        self.rail(a, b, color, width=0.20, flush=flush)
        self.witness(name + "0", a, color=color, label=label, **{axis: name + "0"})
        self.witness(name + "1", b, color=color, **{axis: name + "1"})


def spare_plate(
    title: str,
    tag: str,
    *,
    fixture: Literal["tray", "mask", "rack", "lens", "housing"] = "tray",
) -> Plate:
    """A disconnected neighboring setup with different fixing and witness colors."""
    s = OpticalSurvey(title, (0, 10, 0, 6), theme="linen")
    s.rect((5, 3), (5.8, 2.8), WOOD, height=0.09)
    match fixture:
        case "mask":
            s.rect((5, 3), (4.8, 2.3), STEEL, height=0.10)
            for y in (2.45, 3.55):
                s.rect((5, y), (3.1, 0.38), SHADOW, height=0.01, foot=0.35)
            for x in (3, 7):
                s.rect((x, 3), (0.47, 2.5), RUST, height=0.22)
        case "rack":
            for y in (2, 3, 4):
                s.rail((3, y), (7, y), STEEL, width=0.15)
            s.rail((3, 2), (3, 4), TEAL, width=0.25)
            s.rail((7, 2), (7, 4), TEAL, width=0.25)
            s.rail((3, 2), (7, 4), RUST, width=0.11)
        case "lens":
            for x in (3.0, 7.0):
                s.rect((x, 3), (0.7, 2.25), STEEL, height=0.27)
            s.plate.disk(s.xy(5.0, 3), 0.9 * s.scale, STEEL, z=0.45)
            s.plate.disk(s.xy(5.0, 3), 0.72 * s.scale, GLASS, z=0.51)
            s.rail((3.2, 2.05), (4.4, 2.55), RUST, width=0.17)
        case "housing":
            for x in (3.0, 5.0, 7.0):
                s.plate.disk(s.xy(x, 3), 0.79 * s.scale, STEEL, z=0.48)
                s.plate.disk(s.xy(x, 3), 0.6 * s.scale, SILVER, z=0.58)
                s.plate.disk(s.xy(x, 3), 0.28 * s.scale, SHADOW, z=0.61)
        case "tray":
            s.rail((3, 2), (7, 2), STEEL, width=0.3)
            s.rail((3, 4), (7, 4), TEAL, width=0.3)
            s.rect((6.65, 3), (1.05, 1.3), RUST, height=0.22)
            s.mark("spare_clamp", (6.65, 3), color=BRASS, z=0.68)
    s.text((5, 1.15), tag, size=0.32)
    return s.plate


def horizontal_candidates(
    state: dict[str, int],
    *,
    title: str,
    bounds: tuple[int, int, int, int],
    ticks: int = 1,
) -> Plate:
    """Read the two ends on four distinct, labeled strips in the common x frame."""
    s = OpticalSurvey(title, bounds, x_ticks=ticks, theme="clay")
    for i, (c, color) in enumerate(zip("ABCD", COLORS, strict=True)):
        y = bounds[2] + 1 + 2 * i
        s.interval(c, state[c + "0"], state[c + "1"], y, axis="x", color=color, label=c)
    return s.plate
