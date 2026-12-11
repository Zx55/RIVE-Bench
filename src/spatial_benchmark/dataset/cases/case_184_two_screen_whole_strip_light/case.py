"""Public point-lamp and full-strip illumination packet."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, geometry
from .profile import PROFILE

_CASE = create_room_case(
    case_id=CASE_ID,
    title="Two seated screens and the calibrated point lamp",
    question="The calibration pin and card are removed, and the slots span the lamp and strip heights. Which strips does the tested lamp illuminate along their entire length? Select all that apply.",
    options={a: f"Strip {a}" for a in "ABCD"},
    query=CASE_ID,
    geometry=geometry,
    count=6,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
CASE = replace(
    _CASE,
    presets=_CASE.presets
    | {"dressed": replace(_CASE.presets["dressed"], width=1500, height=960)},
)
