"""Public setup and camera roles."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="service_gallery_door_views",
    title="Benches through two service-gallery doorways",
    question=(
        "The eye markers and the yellow sign's center are at the same height, below both partition tops. "
        "From which marked positions is the sign's center directly visible? Select all that apply."
    ),
    options={
        "A": "Position A",
        "B": "Position B",
        "C": "Position C",
        "D": "Position D",
    },
    query="service_gallery_door_views",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
