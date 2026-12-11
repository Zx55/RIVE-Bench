"""Question and camera pool for the survey courtyard."""

from math import cos, radians, sin

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import Point, RenderPreset, View
from spatial_benchmark.dataset.cases.case_019_courtyard_shadow.layout import (
    RIG_X,
    geometry,
)

from .profile import PROFILE


def photo(
    i: int, name: str, eye: Point, yaw: float, pitch: float, pixel_focal: float
) -> View:
    az, down = radians(yaw), radians(pitch)
    forward = (sin(az) * cos(down), cos(az) * cos(down), -sin(down))
    aim = tuple(a + b for a, b in zip(eye, forward, strict=True))
    return View(i, name, eye, aim, 36 * pixel_focal / 1200)


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_019_courtyard_shadow.render import (
        courtyard,
    )

    return courtyard(layout, request, preset)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="courtyard_shadow",
    title="Survey Courtyard Ring Shadow",
    question=(
        "The outdoor shots share the same sunlight and level 0.5 m square paving. "
        "The suspended ring is horizontal, on the anchor side of the screen, and as "
        "high as the spare ring on the height rig. It and its wire cast the ring "
        "shadow and adjoining line. Stretch a taut string at paving level from "
        "directly below the ring's center to each numbered anchor. Which strings "
        "cross the full drain width over a metal cover plate? Select all that "
        "apply. One or more may be correct."
    ),
    options={
        letter: f"The string to anchor {i}." for i, letter in enumerate("ABCD", 1)
    },
    layout=geometry,
    query="shadow_recovered_drain_crossings",
    source_views=(
        photo(1, "Courtyard reference post", (1.27, -15.7, 2.1), 0, 36, 900),
        photo(2, "Ring shadow on receiving paving", (2.46, -7.25, 1.8), 0, 29.0, 870),
        photo(3, "Shaded spare height rig", (RIG_X + 0.22, -5.10, 1.60), 0, 0, 930),
        photo(4, "Anchors and recessed drain", (0.22, 14, 4.4), 180, 40.8, 900),
        photo(5, "Screen footing and brass inlay", (-9, 1.42, 1.95), 90, 53, 800),
    ),
    private_views=(
        View(6, "Installed ring and anchor oracle", (-1, -3, 15), (0, 2, 0), 33),
    ),
    presets={
        "prototype": RenderPreset(840, 532, 7, 6),
        "realistic": RenderPreset(1320, 836, 24, 8),
        "dressed": RenderPreset(1320, 836, 24, 8, background_clutter=True),
    },
    hooks=CaseHooks(build_scene=build_scene),
    supports_extra_clutter=True,
)
