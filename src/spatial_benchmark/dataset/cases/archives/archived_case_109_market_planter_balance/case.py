"""Capture the urn and its interchangeable feet using a registered market layout."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import CASE_ID, OPTIONS, QUESTION, QUERY, TITLE, layout
from .profile import PROFILE

CASE = make_case(
    case_id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=layout,
    count=3,
    profile=PROFILE,
    prototype=Path(__file__).with_name("prototype") / "text-prototype.md",
)
