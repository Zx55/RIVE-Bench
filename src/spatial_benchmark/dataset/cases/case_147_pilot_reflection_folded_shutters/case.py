"""Public optics packet and independent shutter views."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, geometry
from .profile import PROFILE

_CASE = create_room_case(
    case_id=CASE_ID,
    title="Reflected pilot and folded shutters",
    question="Which eye–tag pairs work through the two shutters after one mirror reflection? The upper pilot spot samples this mirror’s reflected ray toward the marked test eye. Select all that apply.",
    options={c: f"Pair {c}" for c in "ABCD"},
    query=CASE_ID,
    geometry=geometry,
    count=7,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)

CASE = replace(
    _CASE,
    presets=_CASE.presets
    | {"dressed": replace(_CASE.presets["dressed"], width=1500, height=960)},
)
