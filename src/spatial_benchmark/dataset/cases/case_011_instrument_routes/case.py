"""Public probe-contact item and its render hook."""

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_011_instrument_routes.layout import (
    CONTROL_NAMES,
    OPTIONS,
    SIZE,
    VIEWS,
    geometry,
    view,
)

from .profile import PROFILE

QUESTION = (
    "At each transfer a case slides onto the adjoining carrier along engaged rails "
    "without turning. The ring plaques and index pins stay fixed to the dollies, "
    "and the guide tracks do not cross on their way to the test bays. The keys and "
    "rim screws stay fixed to the cases. Remove the lids from the seated cases "
    "without moving them and lower the marked probe tips straight down to the "
    "instrument surfaces. Which tips touch copper? Select all that apply. One or "
    "more may be correct."
)


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_011_instrument_routes.render import setup

    return setup(layout, request, preset)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="instrument_routes",
    title="Instrument test wing",
    question=QUESTION,
    options={letter: f"Probe {letter}" for letter in OPTIONS},
    layout=geometry,
    query="vertical_probe_contact_after_instrument_handoffs",
    source_views=tuple(map(view, VIEWS)),
    private_views=tuple(map(view, range(7, 7 + len(VIEWS) * len(CONTROL_NAMES)))),
    presets={
        "prototype": RenderPreset(*SIZE, 2, 8),
        "realistic": RenderPreset(*SIZE, 8, 8),
        "dressed": RenderPreset(*SIZE, 10, 8),
    },
    hooks=CaseHooks(build_scene=build_scene),
    supports_extra_clutter=True,
)
