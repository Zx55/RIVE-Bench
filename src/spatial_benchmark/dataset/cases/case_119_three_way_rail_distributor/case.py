"""Public question and cameras for three way rail distributor."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="three_way_rail_distributor",
    title="Three way rail distributor",
    question="With the guide held as shown, release a cart from each marked rail separately. Which collection points receive a cart? Select all that apply.",
    options={
        "A": "Collection point A",
        "B": "Collection point B",
        "C": "Collection point C",
        "D": "Collection point D",
    },
    query="three_way_rail_distributor",
    layout=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
