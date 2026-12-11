"""Public question and cameras for two prong cabinet ports."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="two_prong_cabinet_ports",
    title="Two prong cabinet ports",
    question="Keeping the tester upright, push only its two pins straight through each bay in turn. In which bay can both pins pass through both panels and reach their pads? Choose one.",
    options={"A": "Bay A", "B": "Bay B", "C": "Bay C", "D": "Bay D"},
    query="two_prong_cabinet_ports",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
