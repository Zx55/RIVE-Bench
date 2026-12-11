"""Orthographic chart frames with native-RGB recovery of physical witness centers."""

from __future__ import annotations

from collections.abc import Callable
from math import dist
from pathlib import Path
from typing import TYPE_CHECKING, Self

import numpy as np
from PIL import Image

from .spec import Capture, CaptureSession, Record, RenderedCapture, RenderRequest
from spatial_benchmark.dataset.case import RenderPreset

if TYPE_CHECKING:
    from bpy.types import Material, Object, Scene

Point = tuple[float, float]
Color = tuple[float, float, float]
Rgb = tuple[int, int, int]


def linear(channel: int) -> float:
    unit = channel / 255
    return unit / 12.92 if unit <= 0.04045 else ((unit + 0.055) / 1.055) ** 2.4


class Chart:
    """Place rigid parts and survey marks with one registered metric image plane."""

    def __init__(
        self: Self,
        center: Point,
        width: float,
        *,
        upright: bool = False,
    ) -> None:
        self.center = center
        self.width = width
        self.upright = upright
        self.markers: Record = {}
        self.materials: dict[tuple[Rgb, str], Material] = {}

    def location(self: Self, point: Point, height: float) -> tuple[float, float, float]:
        x, y = point
        return (x, -height, y) if self.upright else (x, y, height)

    def surface(self: Self, name: str, rgb: Rgb, shader: str = "diffuse") -> Material:
        from spatial_benchmark.blender.geometry import material

        key = (rgb, shader)
        if key not in self.materials:
            color: Color = tuple(map(linear, rgb))
            self.materials[key] = material(name, color, shader=shader)
        return self.materials[key]

    def box(
        self: Self,
        name: str,
        point: Point,
        size: tuple[float, float, float],
        height: float,
        rgb: Rgb,
        bevel: float = 0.035,
    ) -> Object:
        from spatial_benchmark.blender.objects import cube

        x, y, z = size
        scale = (x, z, y) if self.upright else size
        return cube(
            name, self.location(point, height), scale, self.surface(name, rgb), bevel
        )

    def disc(
        self: Self,
        name: str,
        point: Point,
        radius: float,
        depth: float,
        height: float,
        rgb: Rgb,
        shader: str = "diffuse",
    ) -> Object:
        from math import pi
        from spatial_benchmark.blender.objects import cylinder

        obj = cylinder(
            name,
            self.location(point, height),
            radius,
            depth,
            self.surface(name, rgb, shader),
        )
        if self.upright:
            obj.rotation_euler.x = pi / 2
        return obj

    def witness(
        self: Self,
        name: str,
        point: Point,
        rgb: Rgb,
        height: float,
        radius: float = 0.095,
    ) -> None:
        self.disc(name, point, radius, 0.012, height, rgb, "emission")
        self.markers[name] = {"point": point, "height": height, "rgb": rgb}

    def rod(
        self: Self,
        name: str,
        start: Point,
        end: Point,
        width: float,
        height: float,
        rgb: Rgb,
    ) -> Object:
        from math import atan2

        mid = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        bar = self.box(
            name, mid, (dist(start, end), width, width), height, rgb, width / 5
        )
        theta = atan2(end[1] - start[1], end[0] - start[0])
        if self.upright:
            bar.rotation_euler.y = -theta
        else:
            bar.rotation_euler.z = theta
        return bar

    def text(
        self: Self,
        name: str,
        label: str,
        point: Point,
        height: float,
        size: float,
        rgb: Rgb = (41, 47, 49),
    ) -> None:
        from math import pi
        import bpy

        bpy.ops.object.text_add(location=self.location(point, height))
        obj = bpy.context.object
        obj.name = name
        obj.data.body = label
        obj.data.align_x = "CENTER"
        obj.data.align_y = "CENTER"
        obj.data.size = size
        obj.data.materials.append(self.surface(name, rgb))
        if self.upright:
            obj.rotation_euler.x = pi / 2

    def recess_profile(
        self: Self,
        name: str,
        polygon: tuple[Point, ...],
        depth: float,
        thickness: float,
        rgb: Rgb,
    ) -> Object:
        """Extrude a simple planar witness outline into a solid fixture part."""
        import bpy

        edges = len(polygon)
        vertices = [
            self.location(point, face_depth)
            for face_depth in (depth - thickness / 2, depth + thickness / 2)
            for point in polygon
        ]
        faces = [tuple(reversed(range(edges))), tuple(range(edges, 2 * edges))]
        for i in range(edges):
            j = (i + 1) % edges
            faces.append((i, j, j + edges, i + edges))

        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(self.surface(name, rgb))
        return obj

    def camera(self: Self, name: str) -> Object:
        from spatial_benchmark.blender.geometry import perspective

        target = self.location(self.center, 0.0)
        camera = perspective(self.location(self.center, 13.0), target, 50)
        camera.name = name
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = self.width
        return camera

    def inspect(self: Self, scene: Scene, camera: Object) -> Record:
        from bpy_extras.object_utils import world_to_camera_view
        from mathutils import Vector

        def project(point: Point, height: float) -> list[float]:
            raw = world_to_camera_view(
                scene, camera, Vector(self.location(point, height))
            )
            if not 0 < raw.x < 1 or not 0 < raw.y < 1:
                raise ValueError(f"Out-of-frame chart witness at {point}.")
            return [
                raw.x * scene.render.resolution_x,
                (1 - raw.y) * scene.render.resolution_y,
            ]

        return {
            "projection": camera.data.type,
            "camera_plane": "elevation" if self.upright else "plan",
            "marks": {
                key: {
                    "pixel_window": project(value["point"], value["height"] + 0.006),
                    "rgb": value["rgb"],
                }
                for key, value in self.markers.items()
            },
        }


def chart_session(
    layout: Record,
    request: RenderRequest,
    preset: RenderPreset,
    construct: Callable[[Capture, bool], Chart],
) -> CaptureSession:
    """Build each rigidly registered photograph through the shared capture loop."""
    from spatial_benchmark.blender import geometry

    charts: dict[str, Chart] = {}

    def prepare(capture: Capture) -> Scene:
        scene = geometry.scene()
        geometry.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.view_settings.view_transform = "Standard"
        scene.world.use_nodes = True
        background = scene.world.node_tree.nodes.get("Background")
        background.inputs["Color"].default_value = (0.78, 0.83, 0.90, 1)
        background.inputs["Strength"].default_value = 0.32
        chart = construct(capture, request.extra_clutter or preset.background_clutter)
        chart.camera(capture.view.name)
        charts[capture.view.name] = chart
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        return charts[capture.view.name].inspect(scene, camera)

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            **{key: layout["states"][key] for key in ("base", "twin")},
            "captures": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "path": item.capture.relative_path.as_posix(),
                    "sha256": item.sha256,
                    **item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)


def find_centers(
    path: Path, marks: Record, window_radius: int = 18
) -> dict[str, Point]:
    """Read calibrated-color centroids from windows that only locate the witness."""
    with Image.open(path) as picture:
        pixels = np.array(picture.convert("RGB"), dtype=np.int16)

    centers = {}
    for name, record in marks.items():
        px, py = record["pixel_window"]
        x0, x1 = max(0, round(px) - window_radius), round(px) + window_radius + 1
        y0, y1 = max(0, round(py) - window_radius), round(py) + window_radius + 1
        patch = pixels[y0:y1, x0:x1]
        delta = np.abs(patch - np.array(record["rgb"]))
        ys, xs = np.where(delta.max(axis=2) <= 13)
        if (
            len(xs) < 12
            or min(
                xs.min(),
                ys.min(),
                patch.shape[0] - ys.max() - 1,
                patch.shape[1] - xs.max() - 1,
            )
            < 1
        ):
            raise ValueError(f"Missing or clipped RGB witness {name} in {path.name}.")
        centers[name] = (x0 + float(xs.mean()) + 0.5, y0 + float(ys.mean()) + 0.5)
    return centers


def metric_points(
    centers: dict[str, Point], span: float, error: float = 1.25
) -> dict[str, Record]:
    """Read points in the frame of the visible origin and two equal-scale arms."""
    ox, oy = centers["origin"]
    x_pixels = centers["east"][0] - ox
    y_pixels = oy - centers["north"][1]
    if min(x_pixels, y_pixels) <= 30 or abs(x_pixels - y_pixels) > 2 * error:
        raise ValueError("The survey does not have two registered equal-length arms.")

    pixel_span = (x_pixels + y_pixels) / 2
    result = {}
    for name, (x, y) in centers.items():
        pixels = (x - ox, oy - y)
        bounds = []
        for value in pixels:
            corners = [
                span * (value + a * 2 * error) / (pixel_span + b * 2 * error)
                for a in (-1, 1)
                for b in (-1, 1)
            ]
            bounds.append([min(corners), max(corners)])
        result[name] = {"pixel": [x, y], "bounds": bounds}
    return result


def displacement_bands(
    pixels: Point,
    anchors: dict[str, Point],
    span_mm: float,
    terms: int = 2,
    mark_error: float = 1.25,
) -> list[list[int]]:
    """Round out a signed relative read in the fixed frame, after origin cancellation."""
    from math import ceil, floor

    origin, east, north = (anchors[name] for name in ("origin", "east", "north"))
    x_span, y_span = east[0] - origin[0], origin[1] - north[1]
    if min(x_span, y_span) <= 30 or abs(x_span - y_span) > 2 * mark_error:
        raise ValueError("The chart's two scale arms disagree.")

    span = (x_span + y_span) / 2
    bounds = []
    for coordinate in pixels:
        extremes = [
            span_mm
            * (coordinate + sign * terms * mark_error)
            / (span + stretch * 2 * mark_error)
            for sign in (-1, 1)
            for stretch in (-1, 1)
        ]
        bounds.append([floor(min(extremes)), ceil(max(extremes))])
    return bounds
