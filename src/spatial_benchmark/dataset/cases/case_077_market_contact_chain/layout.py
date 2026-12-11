"""One static contact network beneath a market display."""

from dataclasses import dataclass
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

State = Literal["primary", "swapped-trays", "closed-gap", "grounded-leg"]
Color = tuple[int, int, int]

RUNNER_BOTTOM = 1.14
RUNNER_TOP = 1.31
LEDGER_TOP = 0.88
LEDGER_BOTTOM = 0.74
PAD_GAP_TOP = 1.01
RUNNERS = (-2.37, -0.79, 0.79, 2.37)
TRAY_COLORS = {
    "A": (67, 124, 87),
    "B": (58, 99, 148),
    "C": (206, 171, 104),
    "D": (123, 84, 125),
}


@dataclass(frozen=True)
class Contact:
    runner: int
    ledger: int
    pad_top: float


def trays(state: State) -> tuple[str, ...]:
    return ("C", "A", "B", "D") if state == "swapped-trays" else ("A", "C", "B", "D")


def pads(state: State) -> tuple[Contact, ...]:
    return (
        Contact(0, 0, RUNNER_BOTTOM if state == "closed-gap" else PAD_GAP_TOP),
        Contact(1, 0, RUNNER_BOTTOM),
        Contact(2, 1, RUNNER_BOTTOM),
        Contact(3, 1, PAD_GAP_TOP),
    )


def foot_gap(state: State, ledger: int) -> float:
    return 0.13 if ledger == 1 and state != "grounded-leg" else 0


def answer(state: State) -> str:
    labels = trays(state)
    return "".join(
        sorted(
            labels[stop.runner]
            for stop in pads(state)
            if stop.pad_top == RUNNER_BOTTOM and foot_gap(state, stop.ledger) == 0
        )
    )


CASE_ID = "market_contact_chain"
TITLE = "Contact paths beneath a market display"
QUERY = "downward_market_contact"
QUESTION = (
    "Remove the red trestle, leaving all other parts in place. Which trays still have a "
    "chain of contacts down to the paving? Each step must touch the top of the part below it. "
    "Select all that apply. One or more may be correct."
)
OPTIONS = {
    "A": "The green tray",
    "B": "The blue tray",
    "C": "The tan tray",
    "D": "The purple tray",
}
CORE = (1, 2, 3)
RELEASE = (1, 4, 2, 3)
STATES: dict[str, State] = {"base": "primary", "twin": "closed-gap"}
PRIVATE: dict[int, tuple[int, State]] = {
    12: (2, "swapped-trays"),
    13: (3, "swapped-trays"),
    14: (4, "swapped-trays"),
    21: (1, "grounded-leg"),
    22: (2, "grounded-leg"),
    24: (4, "grounded-leg"),
}
Vec3 = tuple[float, float, float]


def role_for(variant: str, identifier: int) -> tuple[int, State]:
    if identifier in PRIVATE:
        return PRIVATE[identifier]
    return identifier, STATES[variant]


def camera_setup(role: int) -> tuple[Vec3, Vec3, float, int, int]:
    return {
        1: ((0, -6.68, 2.37), (0, 0, 1.24), 30, 1440, 780),
        2: ((0, 9, 1.72), (0, 0, 1.72), 2.05, 1460, 440),
        3: ((0, 4.85, 0.62), (0, 0.68, 0.31), 18.3, 1280, 460),
        4: ((-2.59, 1.82, 1.54), (-2.36, 0.71, 1.06), 43, 1080, 850),
    }[role]


def view(identifier: int) -> View:
    role, _ = role_for("base", identifier)
    eye, aim, _, _, _ = camera_setup(role)
    return View(identifier, f"Market display {identifier:02d}", eye, aim, 36)


def geometry_row(state: State) -> Record:
    return {
        "trays": list(trays(state)),
        "runner_bottom_mm": round(RUNNER_BOTTOM * 1000),
        "ledger_top_mm": round(LEDGER_TOP * 1000),
        "pad_rows": [
            {
                "runner": pad.runner,
                "ledger": pad.ledger,
                "top_mm": round(1000 * pad.pad_top),
            }
            for pad in pads(state)
        ],
        "foot_gap_mm": [round(1000 * foot_gap(state, ix)) for ix in (0, 1)],
        "answer": answer(state),
    }


def geometry() -> Record:
    return {
        "states": {name: geometry_row(state) for name, state in STATES.items()},
        "controls": {
            state: geometry_row(state) for state in ("swapped-trays", "grounded-leg")
        },
    }
