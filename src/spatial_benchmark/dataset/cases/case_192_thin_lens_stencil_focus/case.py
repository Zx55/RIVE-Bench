"""Question about whether candidate screens reach and fit a sharply projected stencil."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case
from .layout import CASE_ID, OPTIONS, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title="Centered stencil and sliding screens",
    question="Which sliding screens can show the full width of the test stencil in sharp focus? Use the thin-lens model. The stencil and screens are centered on the lens axis. Select all that apply.",
    options=OPTIONS,
    query=CASE_ID,
    geometry=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
