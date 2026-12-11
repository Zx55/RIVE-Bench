"""Definition of the two hinged covers exhibit."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.archives.archived_case_062_two_hinged_covers.layout import (
    CASE_ID,
    OPTIONS,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
)
from spatial_benchmark.dataset.cases.archives.archived_case_062_two_hinged_covers.profile import (
    PROFILE,
)


def build_scene(
    config: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.archives.archived_case_062_two_hinged_covers.render import (
        build_scene as build,
    )

    return build(config, request, preset)


_CASE = create_case(
    case_id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    geometry=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)


CASE = replace(_CASE, hooks=replace(_CASE.hooks, build_scene=build_scene))
