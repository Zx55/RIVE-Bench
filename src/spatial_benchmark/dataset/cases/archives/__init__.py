"""Development cases retired from the active authoring registry."""

from functools import cache
from importlib import import_module
from pathlib import Path
from typing import cast

from spatial_benchmark.dataset.authoring.spec import CaseDefinition


@cache
def _archived_cases() -> dict[str, CaseDefinition]:
    cases = {}
    for source in sorted(Path(__file__).parent.glob("archived_case_*/case.py")):
        module = import_module(f"{__name__}.{source.parent.name}.case")
        case = cast(CaseDefinition, module.CASE)
        if case.id in cases:
            raise ValueError(f"Duplicate archived case ID: {case.id}")
        cases[case.id] = case
    return cases


def standby_case(case_id: str) -> CaseDefinition:
    """Resolve an archived source profile by its stable case ID."""
    return _archived_cases()[case_id]
