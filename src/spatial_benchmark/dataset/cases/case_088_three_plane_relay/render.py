"""Assemble independently visible installed mirror planes on signed survey frames."""

from math import ceil, floor, atan2
from typing import Self
from bpy.types import Object
from mathutils import Matrix, Vector
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.blender.optical_survey import (
    AMBER,
    BLUE,
    CHARCOAL,
    PURPLE,
    RUST,
    TEAL,
    P3,
    Studio,
    begin,
)
from .layout import K, answer

PLANES = {
    1: ((0, 1, 0), (0, 0, 1), (-1.25, 1.55, -0.35, 1.65)),
    2: ((1, 0, 0), (0, 1, 0), (-0.65, 5.65, -1.55, 2.45)),
    3: ((0, 1, 0), (0, 0, 1), (1.95, 6.4, -0.75, 2.05)),
    4: ((1, 0, 0), (0, 1, 0), (-0.60, 4.5, 3.50, 6.80)),
    5: ((1, 0, 0), (0, 0, 1), (0.30, 4.15, 4.65, 7.60)),
    6: ((0, 1, 0), (0, 0, 1), (2.85, 6.55, 4.5, 7.35)),
    7: ((1, 0, 0), (0, 0, 1), (0.35, 4.15, 4.65, 7.60)),
    8: ((1, 0, 0), (0, 0, 1), (0.35, 4.15, 4.65, 7.60)),
}
CALIBRATION = {
    1: ((-1, 0), (1, 1)),
    2: ((0, -1), (5, 2)),
    3: ((3, 0), (6, 1)),
    4: ((0, 4), (4, 6)),
    5: ((1, 5), (4, 7)),
    6: ((3, 5), (6, 7)),
    7: ((1, 5), (4, 7)),
    8: ((1, 5), (4, 7)),
}
AXES = {1: "Y Z", 2: "X Y", 3: "Y Z", 4: "X Y", 5: "X Z", 6: "Y Z", 7: "X Z", 8: "X Z"}


class Plate:
    def __init__(self, st: Studio, role: int) -> None:
        ua, va, limits = PLANES[role]
        self.u, self.v = Vector(ua), Vector(va)
        self.n = self.u.cross(self.v)
        self.st = st
        self.bounds = limits
        self.rotation = Matrix((self.u, self.v, self.n)).transposed().to_euler()
        self.marks = {}
        x0, x1, y0, y1 = limits

        self.tile(
            "Machined survey backing",
            (x0 + x1) / 2,
            (y0 + y1) / 2,
            x1 - x0 + 0.10,
            y1 - y0 + 0.10,
            0.04,
            -0.14,
            (0.29, 0.34, 0.34),
        )
        for x in range(ceil(x0), floor(x1) + 1):
            self.tile(
                f"U pitch datum {x}",
                x,
                (y0 + y1) / 2,
                0.013,
                y1 - y0,
                0.007,
                -0.107,
                (0.13, 0.17, 0.18),
                True,
            )
        for y in range(ceil(y0), floor(y1) + 1):
            self.tile(
                f"V pitch datum {y}",
                (x0 + x1) / 2,
                y,
                x1 - x0,
                0.013,
                0.007,
                -0.107,
                (0.13, 0.17, 0.18),
                True,
            )
        for key, pt, c in zip(
            ("lo", "hi"), CALIBRATION[role], (BLUE, AMBER), strict=True
        ):
            self.point(key, *pt, c, 0.027)
        if st.dressed:
            self.tile(
                "Spare key wedge",
                x1 - 0.29,
                y1 - 0.33,
                0.28,
                0.21,
                0.036,
                -0.059,
                (0.38, 0.28, 0.14),
            )
            self.tile(
                "Mounted olive shim",
                x0 + 0.28,
                y0 + 0.36,
                0.16,
                0.25,
                0.045,
                -0.059,
                (0.30, 0.39, 0.24),
            )
        horizontal, vertical = AXES[role].split()
        self.label(f"{vertical} +", x0 + 0.16, y1 - 0.14, CHARCOAL, 0.09)
        self.label(f"{horizontal} +", x1 - 0.19, y0 + 0.16, CHARCOAL, 0.09)
        for x in range(ceil(x0), floor(x1) + 1):
            self.label(str(x), x, y0 + 0.11, CHARCOAL, 0.051)
        for y in range(ceil(y0), floor(y1) + 1):
            self.label(str(y), x0 + 0.10, y, CHARCOAL, 0.051)
        self.label(
            "SPARE"
            if role == 8
            else "I"
            if role == 2
            else "II"
            if role in (3, 4)
            else "III"
            if role == 5
            else "",
            x1 - 0.35,
            y1 - 0.15,
            CHARCOAL,
            0.11,
        )
        # Keep the rail material lit on vertical and horizontal surveys.
        lamp = area(self.pos((x0 + x1) / 2, (y0 + y1) / 2, 3.1), 3.5, 360)
        lamp.rotation_euler = self.rotation

    def pos(self: Self, x: float, y: float, spread: float = 0) -> P3:
        return tuple(K * (self.u * x + self.v * y) + self.n * spread)

    def tile(
        self: Self,
        name: str,
        x: float,
        y: float,
        sx: float,
        sy: float,
        depth: float,
        level: float,
        c: tuple[float, float, float],
        light: bool = False,
    ) -> Object:
        piece = self.st.box(
            name, self.pos(x, y, level), (K * sx, K * sy, depth), c, lit=light
        )
        piece.rotation_euler = self.rotation
        return piece

    def point(
        self: Self,
        key: str,
        x: float,
        y: float,
        c: tuple[float, float, float],
        size: float = 0.031,
    ) -> None:
        pt = self.pos(x, y, 0.075)
        cap = self.st.rod("Physical keyed marker " + key, pt, size, 0.036, c, lit=True)
        cap.rotation_euler = self.rotation
        self.marks[key] = pt

    def label(
        self: Self,
        text: str,
        x: float,
        y: float,
        c: tuple[float, float, float],
        size: float = 0.11,
    ) -> None:
        if not text:
            return
        before = set(self.st.scene.objects.keys())
        self.st.text(text, self.pos(x, y, 0.097), size, c)
        name = (set(self.st.scene.objects.keys()) - before).pop()
        self.st.scene.objects[name].rotation_euler = self.rotation

    def bar(
        self: Self,
        a: tuple[float, float],
        b: tuple[float, float],
        name: str,
        color: tuple[float, float, float],
    ) -> None:
        x, y = a
        u, v = b
        piece = self.tile(
            name,
            (x + u) / 2,
            (y + v) / 2,
            ((u - x) ** 2 + (v - y) ** 2) ** 0.5,
            0.075,
            0.18,
            -0.006,
            color,
        )
        basis = self.rotation.to_matrix() @ Matrix.Rotation(atan2(v - y, u - x), 3, "Z")
        piece.rotation_euler = basis.to_euler()

    def camera(self: Self, role: int) -> Object:
        a, b, c, d = self.bounds
        x, y = (a + b) / 2, (c + d) / 2
        view = self.st.direct_panel(
            self.pos(x, y, 4),
            self.pos(x, y, 0),
            max((b - a) * K, (d - c) * K * 1.65) * 1.04,
            f"Installed survey {role}",
        )
        view.rotation_euler = self.rotation
        return view


def build(st: Studio, w: Record, role: int) -> tuple[Object, dict[str, P3]]:
    p = Plate(st, role)
    first, second, third = w["mirrors"]
    if role == 1:
        for k, (y, z), color in zip(
            "ABCD", w["launch"], (TEAL, RUST, PURPLE, AMBER), strict=True
        ):
            p.point(k, y, z, color, 0.043)
            p.label(k, y, z + 0.19, CHARCOAL)
        p.label("LAUNCH +X", 0.15, -0.20, CHARCOAL, 0.105)
    elif role in (2, 3, 5, 8):
        if role == 2:
            a, b = (first - 1.22, -1.22), (first + 1.22, 1.22)
        elif role == 3:
            a, b = (second - 0.26, -0.26), (second + 1.28, 1.28)
        elif role == 5:
            a, b = (1.05, third - 1.05), (3.02, third - 3.02)
        else:
            a, b = (1.05, 5.13), (3.02, 7.10)
        p.bar(a, b, "Actual reflecting metal face", (0.55, 0.66, 0.68))
        ref = tuple((x + y) / 2 for x, y in zip(a, b, strict=True))
        p.point("center", *ref, TEAL if role != 3 else RUST)
        p.point("mount", *a, PURPLE)
    elif role == 4:
        lo, hi = w["middle_span"]
        p.tile(
            "Finite polished patch",
            (lo + hi) / 2,
            5.13,
            hi - lo,
            0.35,
            0.08,
            0.008,
            (0.54, 0.65, 0.66),
        )
        p.point("span-lo", lo, 5.13, RUST)
        p.point("span-hi", hi, 5.13, RUST)
    elif role == 7:
        x = w["exit_x"]
        _, _, z0, z1 = w["exit"]
        p.bar(
            (x, z0 - 0.13),
            (x, z1 + 0.13),
            "Registered exit frame edge",
            (0.17, 0.21, 0.23),
        )
        p.point("exit-x", x, (z0 + z1) / 2, TEAL)
        p.label("EXIT PLANE", x, z1 + 0.40, CHARCOAL, 0.09)
    else:
        y0, y1, z0, z1 = w["exit"]
        p.label("EXIT", (y0 + y1) / 2, z1 + 0.30, CHARCOAL, 0.09)
        for k, pt in {"lower": (y0, z0), "upper": (y1, z1)}.items():
            p.point(k, *pt, TEAL)
        p.tile(
            "Left aperture jamb",
            y0 - 0.065,
            (z0 + z1) / 2,
            0.13,
            z1 - z0 + 0.26,
            0.12,
            -0.022,
            (0.17, 0.21, 0.23),
        )
        p.tile(
            "Right aperture jamb",
            y1 + 0.065,
            (z0 + z1) / 2,
            0.13,
            z1 - z0 + 0.26,
            0.12,
            -0.022,
            (0.17, 0.21, 0.23),
        )
        p.tile(
            "Lower aperture jamb",
            (y0 + y1) / 2,
            z0 - 0.065,
            y1 - y0,
            0.13,
            0.12,
            -0.022,
            (0.17, 0.21, 0.23),
        )
        p.tile(
            "Upper aperture jamb",
            (y0 + y1) / 2,
            z1 + 0.065,
            y1 - y0,
            0.13,
            0.12,
            -0.022,
            (0.17, 0.21, 0.23),
        )
    return p.camera(role), p.marks


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan,
        request,
        preset,
        build,
        {v: answer(plan["worlds"][v]) for v in ("base", "twin")},
    )
