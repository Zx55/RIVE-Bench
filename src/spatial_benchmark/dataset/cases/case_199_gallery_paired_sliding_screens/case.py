"""Public setup and camera roles."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="gallery_paired_sliding_screens",
    title="Gallery access during the paired shutter test",
    question="During the shutter test, which rooms have an open route from the lobby at every fixed shutter position? Either route can count at each position. Treat any nonzero gap as open. Select all that apply.",
    options={"A": "Room A", "B": "Room B", "C": "Room C", "D": "Room D"},
    query="gallery_paired_sliding_screens",
    layout=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)

CASE = replace(
    CASE,
    presets=CASE.presets
    | {"dressed": replace(CASE.presets["dressed"], width=1800, height=1020)},
)
