"""Shared camera and fixture primitives for registered optical bench surveys."""

from collections.abc import Callable
from pathlib import Path
from math import pi

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

RGB = tuple[float, float, float]
P3 = tuple[float, float, float]
RoleBuilder = Callable[["Studio", Record, int], tuple[Object, dict[str, P3]]]
TEAL = (0.025, 0.46, 0.43)
RUST = (0.63, 0.08, 0.035)
BLUE = (0.045, 0.22, 0.70)
AMBER = (0.79, 0.37, 0.04)
PURPLE = (0.36, 0.07, 0.53)
BONE = (0.76, 0.72, 0.61)
CHARCOAL = (0.025, 0.031, 0.033)


class Studio:
    def __init__(self, preset: RenderPreset, dressed: bool) -> None:
        self.scene = geometry.scene()
        geometry.configure_render(
            self.scene, preset.width, preset.height, preset.threads, preset.samples
        )
        self.scene.view_settings.view_transform = "Standard"
        self.scene.view_settings.look = "None"
        self.scene.cycles.max_bounces = 2
        self.scene.cycles.diffuse_bounces = 1
        self.scene.world.color = (0.10, 0.10, 0.10)
        self.materials: dict[tuple[RGB, bool], Material] = {}
        self.dressed = dressed
        self.mark_names: dict[str, Object] = {}
        self.seed = preset.width

    def surface(self, color: RGB, lit: bool = False) -> Material:
        key = color, lit
        if key not in self.materials:
            self.materials[key] = geometry.material(
                f"Finish {len(self.materials) + 1}",
                color,
                shader="emission" if lit else "diffuse",
            )
        return self.materials[key]

    def box(
        self,
        name: str,
        center: P3,
        dimensions: P3,
        color: RGB,
        *,
        lit: bool = False,
    ) -> Object:
        item = geometry.block(name, center, dimensions, self.surface(color, lit))
        self.mark_names[name] = item
        return item

    def rod(
        self,
        name: str,
        center: P3,
        radius: float,
        depth: float,
        color: RGB,
        *,
        wall: bool = False,
        lit: bool = False,
    ) -> Object:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=48, radius=radius, depth=depth, location=center
        )
        item = bpy.context.object
        if wall:
            item.rotation_euler.y = pi / 2
        item.name = name
        item.data.materials.append(self.surface(color, lit))
        self.mark_names[name] = item
        return item

    def text(self, body: str, point: P3, scale: float, color: RGB = CHARCOAL) -> None:
        curve = bpy.data.curves.new(f"Lettering {body}", "FONT")
        curve.body = body
        curve.align_x = "CENTER"
        curve.align_y = "CENTER"
        curve.size = scale
        curve.materials.append(self.surface(color, True))
        obj = bpy.data.objects.new(f"Painted {body}", curve)
        self.scene.collection.objects.link(obj)
        obj.location = point

    def direct_panel(self, origin: P3, look: P3, width: float, name: str) -> Object:
        camera = geometry.perspective(origin, look, 55)
        camera.name = name
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = width
        return camera

    def plan_camera(self, x: float, y: float, width: float, name: str) -> Object:
        return self.direct_panel((x, y, 18), (x, y, 0), width, name)

    def wall_camera(
        self, x: float, y: float, z: float, width: float, name: str
    ) -> Object:
        return self.direct_panel((x - 0.65, y, z), (x, y, z), width, name)

    def bench(self, x0: int, x1: int, y0: int, y1: int, step: float = 1.0) -> None:
        sx, sy = (x1 - x0) * step, (y1 - y0) * step
        u, v = (x0 + x1) * step / 2, (y0 + y1) * step / 2
        self.box(
            "Shared graphite bench floor",
            (u, v, -0.07),
            (sx + 0.38, sy + 0.38, 0.12),
            (0.32, 0.34, 0.30),
        )
        for x in range(x0, x1 + 1):
            self.box(
                f"Tile column {x}",
                (x * step, v, -0.004),
                (0.009, sy, 0.009),
                (0.135, 0.146, 0.14),
            )
        for y in range(y0, y1 + 1):
            self.box(
                f"Tile row {y}",
                (u, y * step, -0.004),
                (sx, 0.009, 0.009),
                (0.135, 0.146, 0.14),
            )
        self.box(
            "Long blue register", (u, 0, 0.008), (sx, 0.026, 0.012), BLUE, lit=True
        )
        self.box(
            "Brass register at positive transverse side",
            (u, (y1 - 0.28) * step, 0.008),
            (sx, 0.019, 0.012),
            AMBER,
            lit=True,
        )
        area((u, v, 7), max(sx, sy) * 0.8, 1700 * (step + 0.3))
        if self.dressed:
            self.box(
                "Storage tray",
                ((x1 - 0.48) * step, (y1 - 0.63) * step, 0.13),
                (0.52 * step, 0.67 * step, 0.25),
                (0.15, 0.23, 0.22),
            )
            self.box(
                "Cardboard sleeves",
                ((x0 + 0.45) * step, (y0 + 0.53) * step, 0.11),
                (0.36 * step, 0.52 * step, 0.21),
                (0.32, 0.22, 0.12),
            )

    def pins(self, positions: dict[str, P3], size: float = 0.078) -> None:
        for identity, point in positions.items():
            color = (TEAL, RUST, BLUE, AMBER, PURPLE)[len(self.mark_names) % 5]
            self.rod(identity, point, size, 0.019, color, lit=True)

    def plan_label(self, label: str, point: P3, radius: float, color: RGB) -> None:
        self.rod(f"Socket {label}", point, radius, 0.08, color, lit=True)
        x, y, z = point
        self.text(label, (x, y, z + 0.043), radius * 1.20, BONE)


def begin(
    plan: Record,
    request: RenderRequest,
    preset: RenderPreset,
    builder: RoleBuilder,
    answers: dict[str, str],
) -> CaptureSession:
    state: Record = {}

    def prepare(capture: Capture) -> Scene:
        studio = Studio(preset, preset.background_clutter or request.extra_clutter)
        role = capture.view.id if capture.view.id < 10 else capture.view.id % 10
        variant = (
            capture.variant
            if capture.view.id < 10
            else plan["controls"][str(capture.view.id)]
        )
        camera, marks = builder(studio, plan["worlds"][variant], role)
        camera.name = capture.view.name
        state.update(camera=camera, marks=marks, studio=studio, population=variant)
        return studio.scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        projected = {}
        for name, point in state["marks"].items():
            p = world_to_camera_view(scene, camera, Vector(point))
            projected[name] = [
                round(p.x * preset.width, 4),
                round((1 - p.y) * preset.height, 4),
            ]
        studio = state["studio"]
        meshes = {
            name: [list(item.location), list(item.dimensions)]
            for name, item in studio.mark_names.items()
        }
        return {
            "population": state["population"],
            "marks_px": projected,
            "orientation": [list(row) for row in camera.matrix_world],
            "projection": camera.data.type,
            "geometry": meshes,
        }

    def finish(output: Path, rendered: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": plan,
            "worlds": plan["worlds"],
            "answers": answers,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "sha256": row.sha256,
                    "findings": row.findings,
                }
                for row in rendered
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
