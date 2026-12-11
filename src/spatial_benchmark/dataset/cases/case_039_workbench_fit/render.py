"""Blender scene assembly for workbench fit."""

from pathlib import Path

import bpy

from spatial_benchmark.blender.geometry import perspective
from spatial_benchmark.dataset.authoring.render import save_blend
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.dataset.cases.case_039_workbench_fit import layout as s
from spatial_benchmark.dataset.rooms.tiled import Room, uncertain_object


def build(room: Room, twin: bool, trial_placement: bool) -> None:
    half_width = s.BAY_WIDTH / 2
    bench_depth = s.BENCH_BACK - s.BAY_FRONT
    room.box(
        "Workbench top",
        (0, s.BAY_FRONT + bench_depth / 2, s.BAY_HEIGHT + 0.05),
        (1.28, bench_depth, 0.10),
        "oak",
    )
    for x in (-half_width - 0.045, half_width + 0.045):
        for y in (s.BAY_FRONT + 0.0375, s.BENCH_BACK - 0.07):
            room.box(
                "Workbench leg",
                (x, y, s.BAY_HEIGHT / 2),
                (0.09, 0.075, s.BAY_HEIGHT),
                "slate",
            )
    stop = room.box(
        "Backstop inside the bay",
        (0, s.BAY_FRONT + s.usable_depth(twin) + 0.037, 0.23),
        (s.BAY_WIDTH, 0.074, 0.46),
        "rust",
    )
    uncertain_object(stop)

    width, depth, height = s.BIN
    x, y = (0.0, s.usable_depth(twin) - depth / 2) if trial_placement else (1.07, -0.86)
    room.box(
        "Storage bin body",
        (x, y, (height - 0.048) / 2),
        (width - 0.025, depth - 0.025, height - 0.048),
        "blue",
        0.033,
    )
    room.box(
        "Storage bin lid", (x, y, height - 0.024), (width, depth, 0.048), "blue", 0.018
    )
    room.box(
        "Bin grip",
        (x, y - depth / 2 + 0.0085, height - 0.104),
        (0.28, 0.017, 0.071),
        "steel",
        0.007,
    )
    if room.dressed:
        room.box(
            "Closed tool case", (-0.19, 0.61, 0.811), (0.48, 0.30, 0.122), "sage", 0.025
        )
        room.box(
            "Tool case handle", (-0.19, 0.435, 0.811), (0.19, 0.057, 0.043), "slate"
        )
        for x, z, color in ((0.40, 0.88, "ivory"), (0.22, 0.865, "linen")):
            room.round("Small workshop can", (x, 0.76, z), 0.059, 2 * (z - 0.75), color)
        room.box("Stacked offcuts", (-0.96, 1.56, 0.10), (0.46, 0.27, 0.20), "oak")
        room.box(
            "Padded kneeling mat",
            (1.46, -1.91, 0.02),
            (0.44, 0.61, 0.041),
            "sage",
            0.021,
        )


def add_extra_clutter(room: Room) -> None:
    """Add workshop objects outside the bay, its readout, and the shared tile cues."""
    room.box("Clouded wall shelf", (-1.30, 1.64, 1.09), (1.22, 0.20, 0.06), "oak")
    for index, (height, color) in enumerate(
        ((0.23, "ivory"), (0.15, "sage"), (0.20, "rust"))
    ):
        x = -1.72 + 0.20 * index
        room.round("Finish jar", (x, 1.60, 1.12 + height / 2), 0.062, height, color)
        room.round("Jar cap", (x, 1.60, 1.12 + height), 0.065, 0.026, "slate")
    room.box("Wall notice board", (-1.26, 1.69, 1.58), (0.80, 0.035, 0.52), "linen")
    for x, height in ((-1.44, 0.14), (-1.23, 0.21), (-1.07, 0.17)):
        room.box("Paper note", (x, 1.669, 1.57), (0.12, 0.004, height), "ivory")
    room.box("Spare low crates", (-1.75, 1.54, 0.17), (0.53, 0.22, 0.34), "linen")
    room.box("Spare crate lid", (-1.75, 1.54, 0.35), (0.55, 0.24, 0.045), "oak")


def open_scene(request: RenderRequest) -> CaptureSession:
    def prepare_capture(capture: Capture) -> bpy.types.Scene:
        room = Room(request.stage, request.assets)
        build(room, capture.variant == "twin", capture.private)
        if request.extra_clutter:
            add_extra_clutter(room)
        view = capture.view
        if view.id == s.SIDE_VIEW:
            room.scene.render.resolution_y = round(
                room.scene.render.resolution_x * 0.43
            )
            camera = perspective(view.eye, view.look_at, view.lens_mm)
            camera.name = view.name
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = 3.05
        return room.scene

    def after_capture(
        scene: bpy.types.Scene, camera: bpy.types.Object, capture: Capture, output: Path
    ) -> None:
        if (
            request.stage != "prototype"
            and capture.variant == "base"
            and not capture.private
            and capture.view.id == 3
        ):
            save_blend(output / "private/room.blend")

    def finish_pool(output: Path, captures: list[RenderedCapture]) -> Record:
        return {variant: s.world_query(variant == "twin") for variant in VARIANTS}

    return CaptureSession(
        prepare_capture, after_capture=after_capture, finish_pool=finish_pool
    )
