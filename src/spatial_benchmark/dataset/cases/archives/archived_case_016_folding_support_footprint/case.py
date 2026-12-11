"""Definition of the folding support footprint exhibit."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case

from spatial_benchmark.dataset.cases.archives.archived_case_016_folding_support_footprint.layout import (
    CASE_ID,
    OPTIONS,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
)
from spatial_benchmark.dataset.cases.archives.archived_case_016_folding_support_footprint.profile import (
    PROFILE,
)

CASE = create_case(
    case_id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    geometry=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
