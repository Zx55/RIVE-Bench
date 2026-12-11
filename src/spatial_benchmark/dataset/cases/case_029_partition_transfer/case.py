"""Public item and render hook for the survey-marker partition."""

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_029_partition_transfer.layout import (
    CAPTURES,
    COLORS,
    SIZE,
    camera,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "The two photos show opposite faces of one straight partition and share at "
    "least three consecutive piers. All piers are equal in width and have aligned "
    "centers through the wall. Extend a line from the orange marker's center "
    "perpendicular to the partition. Which plate's center is closest along the wall "
    "to where the line exits?"
)


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_029_partition_transfer.render import (
        partition_transfer,
    )

    return partition_transfer(layout, request, preset)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="partition_transfer",
    title="Survey marker across the partition",
    question=QUESTION,
    options=dict(zip("ABCD", (color.capitalize() for color in COLORS), strict=True)),
    layout=geometry,
    query="reversed_partition_normal_nearest_plate",
    source_views=tuple(map(camera, (1, 2))),
    private_views=tuple(map(camera, sorted(set(CAPTURES) - {1, 2}))),
    presets={
        "prototype": RenderPreset(*SIZE, 4, 8),
        "realistic": RenderPreset(*SIZE, 16, 8),
        "dressed": RenderPreset(*SIZE, 24, 8),
    },
    hooks=CaseHooks(build_scene=build_scene),
    supports_extra_clutter=True,
)
