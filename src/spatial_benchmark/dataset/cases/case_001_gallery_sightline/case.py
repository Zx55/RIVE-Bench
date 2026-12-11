"""Gallery sightline question and original camera pool."""

from math import radians, tan

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.case_001_gallery_sightline.layout import (
    BASE,
    as_metres,
    cameras,
    geometry,
)

from .profile import PROFILE

QUERY = "gallery_registered_sightline"
VIEW_NAMES = (
    "Floor markers and west threshold",
    "First opening bank",
    "Second opening bank",
    "Repeated gallery fixtures",
    "West return tile courses",
    "North return turn grates",
    "East return tile courses",
    "Rear clip and inner grate",
)


def focal_mm(fov: float) -> float:
    return 18 / tan(radians(fov / 2))


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_001_gallery_sightline.render import (
        build_gallery,
    )

    return build_gallery(layout, request, preset)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="gallery_sightline",
    title="Gallery Sightline Survey",
    question=(
        "The red clip marks the back of one of the two white discs. If your eye "
        "were directly above each floor marker's center at disc-center height, from "
        "which markers could you see the marked disc's center directly? Select all "
        "that apply. One or more may be correct."
    ),
    options={
        "A": "Orange marker",
        "B": "Blue marker",
        "C": "Green marker",
        "D": "Purple marker",
    },
    layout=geometry,
    query=QUERY,
    source_views=tuple(
        View(
            index,
            name,
            as_metres(camera.eye),
            as_metres(camera.aim),
            focal_mm(camera.fov),
        )
        for index, (name, camera) in enumerate(
            zip(VIEW_NAMES, cameras(BASE), strict=True), start=1
        )
    ),
    presets={
        "prototype": RenderPreset(720, 464, 4, 8),
        "realistic": RenderPreset(1280, 824, 14, 12),
        "dressed": RenderPreset(1280, 824, 14, 12, background_clutter=True),
    },
    hooks=CaseHooks(build_scene=build_scene),
    supports_extra_clutter=True,
)
