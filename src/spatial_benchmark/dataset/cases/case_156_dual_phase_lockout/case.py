"""Register the clockwork views with the common authoring pipeline."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, TITLE, layout
from .profile import PROFILE

MECHANISM = make_case(
    case_id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=layout,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).with_name("prototype") / "text-prototype.md",
)
DRESSED = replace(MECHANISM.presets["dressed"], width=1800, height=960)
CASE = replace(MECHANISM, presets={**MECHANISM.presets, "dressed": DRESSED})
