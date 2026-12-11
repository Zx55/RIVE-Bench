"""Native views of the candidate rods and fitted sleeve geometry."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.mechanical_register import (
    BRONZE,
    DARK,
    METAL,
    STUD,
    RegisterReading,
    direction,
    foil,
    key,
    register,
)
from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    INK,
    ORIGIN,
    UNIT,
    Plate,
    Point2,
)

RULER_SCALE = 0.42
BED = (172, 164, 144)
COUNTERFACE = (81, 124, 136)


def indexed_axis(
    plate: Plate,
    name: str,
    zero: Point2,
    axis: str,
    low: int,
    high: int,
) -> None:
    dx, dy = (RULER_SCALE, 0) if axis == "x" else (0, RULER_SCALE)

    def point(n: int) -> Point2:
        return zero[0] + n * dx, zero[1] + n * dy

    plate.strip(point(low), point(high), DARK, width=0.045, z=0.47)
    for i in range(low, high + 1):
        w, h = (0.027, 0.20) if axis == "x" else (0.20, 0.027)
        plate.rect(point(i), (w, h), CREAM, depth=0.023, z=0.51)
        if i in {low, 0, high}:
            x, y = point(i)
            margin = (0, -0.28) if axis == "x" else (-0.31, 0)
            plate.label(
                (x + margin[0], y + margin[1]), str(i), size=0.23, color=CREAM, z=0.55
            )
    plate.stud(name + "_low", point(low), ORIGIN, radius=0.118, z=0.67)
    plate.stud(name + "_high", point(high), UNIT, radius=0.118, z=0.67)


def bind_axis(
    plate: Plate,
    measurement: str,
    fiducial: str,
    axis_id: str,
    axis: str,
    low: int,
    high: int,
    value: int,
) -> None:
    plate.measuring(
        measurement,
        fiducial,
        axis_id + "_low",
        axis_id + "_high",
        axis=axis,
        units=high - low,
        value=value - low,
    )
    plate.measurements[measurement]["start"] = low


def rod_view(state: dict[str, int], is_plan: bool) -> Plate:
    direction_field = "y" if is_plan else "z"
    axis_name = direction_field.upper()
    plate = Plate(f"Matched fixture rods / X-{axis_name} gauge", 23, 15.5)
    plate.rect((0, 0), (22.6, 15.10), BED, depth=0.19, z=0.15)
    plate.label((0, 7.03), f"TRIAL RODS / X-{axis_name} REGISTER", size=0.54)
    plate.label((0, -6.96), "SAME X=0 STOP AND SAME A-D RODS", size=0.34)
    for letter, (cx, cy) in zip(
        "ABCD",
        ((-5.36, 3.42), (5.45, 3.42), (-5.36, -3.02), (5.45, -3.02)),
        strict=True,
    ):
        plate.rect((cx, cy), (9.3, 5.52), COUNTERFACE, depth=0.23, z=0.34)
        plate.label((cx + 3.84, cy + 1.96), letter, size=0.51, color=CREAM, z=0.49)
        ox = cx - 3.02
        oy = cy + (0.09 if is_plan else -1.82)
        low, high = (-5, 5) if is_plan else (-1, 8)
        indexed_axis(plate, letter + "_x", (ox, cy - 2.38), "x", -1, 15)
        indexed_axis(plate, letter + "_cross", (cx - 4.04, oy), "y", low, high)
        plate.strip(
            (ox, cy - 2.22), (ox, cy + 2.30), (141, 169, 169), width=0.042, z=0.46
        )
        x = state[letter + "x"]
        first, last = (state[letter + direction_field + str(i)] for i in range(2))
        start = ox, oy + RULER_SCALE * first
        end = ox + RULER_SCALE * x, oy + RULER_SCALE * last
        plate.strip(start, end, BRONZE, width=0.60 * RULER_SCALE, z=0.57)
        for index, at in enumerate((start, end)):
            fiducial = letter + str(index)
            plate.stud(fiducial, at, STUD, radius=0.123, z=0.76)
            bind_axis(
                plate,
                letter + direction_field + str(index),
                fiducial,
                letter + "_cross",
                "y",
                low,
                high,
                first if index == 0 else last,
            )
        if is_plan:
            bind_axis(plate, letter + "x", letter + "1", letter + "_x", "x", -1, 15, x)
    return plate


def axial_fixture(plate: Plate, state: dict[str, int], anchor: Point2) -> None:
    cx, cy = anchor
    left = cx - 4.88
    pitch = 0.73
    plate.rect((cx, cy - 0.60), (10.22, 0.26), DARK, depth=0.15, z=0.42)
    for index, housing in enumerate(("near", "far")):
        start, stop = (state[housing + suffix] for suffix in ("_in", "_out"))
        first, last = left + pitch * start, left + pitch * stop
        mid = (first + last) / 2
        for y in (-0.16, 0.48):
            plate.rect((mid, cy + y), (last - first, 0.15), METAL, depth=0.15, z=0.51)
        for x in (first, last):
            plate.rect((x, cy + 0.15), (0.07, 0.64), BRONZE, depth=0.19, z=0.54)
        plate.label(
            (mid, cy + 0.87),
            "NEAR / ON ZERO" if index == 0 else "FAR / ECCENTRIC",
            size=0.25,
        )
    direction(plate, (left - 0.12, cy - 0.76), (left + 9, cy - 0.76))


def face_view(state: dict[str, int]) -> Plate:
    survey = Survey(
        "Installed eccentric rear sleeve", (-7.6, 7.6, -4.1, 7.4), theme="slate"
    )
    survey.axis("x", -7, 7)
    survey.axis("y", -3, 7)
    plate = survey.plate
    cx, cz = state["far_y"], state["far_z"]
    zero_x, zero_z = survey.xy(0, 0)
    plate.rect((zero_x, zero_z + 1.24), (10.18, 6.63), METAL, depth=0.31, z=0.37)
    survey.segment((-6.8, 0), (6.8, 0), (131, 163, 165), width=0.042, height=0.57)
    survey.segment((0, -2.7), (0, 6.8), (131, 163, 165), width=0.042, height=0.57)

    local = survey.xy(cx, cz)
    radius = state["far_radius"] * survey.scale
    # A curled metal rim encloses the dark, empty clear inner cross-section.
    plate.disk(local, radius, DARK, z=0.64)
    plate.disk(local, radius - 0.11, (35, 49, 55), z=0.68)
    for i in range(40):
        a, b = (2 * pi * j / 40 for j in (i, i + 1))
        outer = radius + 0.135
        p = local[0] + outer * cos(a), local[1] + outer * sin(a)
        q = local[0] + outer * cos(b), local[1] + outer * sin(b)
        plate.strip(p, q, BRONZE, width=0.18, z=0.72)
    survey.mark("bore_center", (cx, cz), color=STUD, size=0.13, z=0.86)
    survey.read("far_y", "bore_center", "x", cx)
    survey.read("far_z", "bore_center", "y", cz)

    # Two alternative mount notches share the same Z datum. The fixed keeper
    # is installed on exactly one of them and marks the actual ring.
    for sign in (-1, 1):
        datum = survey.xy(sign * 5.91, cz + 0.42)
        key(plate, datum, "square", scale=0.80)
        if sign * cx > 0:
            plate.rect(datum, (0.31, 0.18), (65, 159, 109), depth=0.20, z=0.85)
    survey.text((0, 7.02), "FITTED REAR SLEEVE / Y-Z FACE", size=0.48, z=0.72)
    survey.text((0, -2.58), "NEAR SLEEVE AXIS DEFINES ZERO", size=0.30, z=0.58)
    survey.text((6.18, -1.58), "+Y", size=0.36, z=0.63)
    survey.text((-0.51, 6.15), "+Z", size=0.32, z=0.60)
    survey.arrow((5.13, -1.02), (6.30, -1.02), INK)
    survey.arrow((0, 4.93), (0, 6.10), INK)
    return plate


def observations(state: dict[str, int]) -> list[Plate]:
    reads = tuple(
        RegisterReading(side + field, f"{side.upper()} {label}", role)
        for side in ("near", "far")
        for field, label, role in (
            ("_in", "INLET FACE / X", "stop"),
            ("_out", "OUTLET FACE / X", "stop"),
            ("_radius", "CLEAR INNER RADIUS", "jaw"),
        )
    )
    axial = register(
        "Independent short sleeve spans",
        reads,
        state,
        {r.key: (-1, 14) for r in reads},
        note="NEAR AXIS AT Y=0 Z=0 / FITTED REAR FACE OFFSET IS SURVEYED SEPARATELY",
        theme=0,
        fitting="square",
        illustration=axial_fixture,
    )
    return [
        rod_view(state, True),
        rod_view(state, False),
        axial,
        face_view(state),
        foil(
            "Uninstalled drill guide",
            identity="ROUND KEY / CENTRED SPARE",
            shape="circle",
            span=8.7,
            offsets=(-2.65, 1.12, 3.45),
            theme=2,
        ),
    ]
