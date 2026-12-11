"""Recover a hidden disk from two optical bearings, then evaluate catch carts."""

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.case_012_stage_lighting.layout import (
    LETTERS,
    SOURCE_IDS,
    VIEW_NAMES,
    camera,
    layout,
)

from spatial_benchmark.dataset.cases.case_012_stage_lighting.prototype.diagram import (
    draw_workshop,
)

from .profile import PROFILE

QUESTION = (
    "The lamp casts the disk's shadow. Its lens is directly above the brass peg on "
    "the occupied base plate on row 0. The shadow screen is at column −6; its "
    "bottom labels are floor rows. The viewing hood is level and aimed along its "
    "brass floor strip. Its two notches are 2° either side of aim. The upright "
    "mirror's reflecting face is above the inner shoe edge, parallel to the "
    "columns. Pale column ticks and amber row ticks refer to the shared floor grid.\n\n"
    "After the optical shots the carts can roll straight along their arrows "
    "unobstructed, toward increasing rows or columns as marked. The chalk stripes "
    "line up with the inner side edges of the trays. Which carts can move so that "
    "the point directly below the red disk's center is inside their opening? Select "
    "all that apply. One or more may be correct."
)


def view(identifier: int) -> View:
    eye, aim, lens, _ = camera(identifier)
    return View(identifier, VIEW_NAMES[identifier - 1], eye, aim, lens)


def build_scene(
    config: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_012_stage_lighting.render import (
        stage_lighting,
    )

    return stage_lighting(config, request, preset)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="stage_lighting",
    title="Stage-lighting catch carts",
    question=QUESTION,
    options={letter: f"Cart {letter}" for letter in LETTERS},
    layout=layout,
    query="stage_lighting_swept_catch_openings",
    source_views=tuple(map(view, SOURCE_IDS)),
    presets={
        "prototype": RenderPreset(784, 560, 6, 6),
        "realistic": RenderPreset(980, 700, 12, 6),
        "dressed": RenderPreset(980, 700, 12, 6),
    },
    hooks=CaseHooks(draw_text=draw_workshop, build_scene=build_scene),
    supports_extra_clutter=True,
)
