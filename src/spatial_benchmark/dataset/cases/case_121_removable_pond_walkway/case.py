"""Public question and cameras for removable pond walkway."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="removable_pond_walkway",
    title="Removable pond walkway",
    question=(
        "The plank is shown feet up. Turn it feet down and fit its front peg in a triangular socket. "
        "At which crossings can both feet seat flush with the plank level? Select all that apply."
    ),
    options={
        "A": "Crossing A",
        "B": "Crossing B",
        "C": "Crossing C",
        "D": "Crossing D",
    },
    query="removable_pond_walkway",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
