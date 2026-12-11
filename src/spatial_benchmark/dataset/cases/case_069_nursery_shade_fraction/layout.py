"""Scene layouts and public task for the nursery shade fraction."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import alternative, configuration
from .model import POSES

CASE_ID = "nursery_shade_fraction"
TITLE = "Nursery shade fraction"
QUERY = "nursery_shadow_union"
QUESTION = (
    "The lower shade board is pictured at its check position before it is slid into place. "
    "Use the occupied stop shown in the fitting close-up. For the sun direction in the "
    "post-and-shadow photo, which marked beds would have more than half their ground area "
    "shaded by at least one of the two horizontal boards? The overhead bed photo predates "
    "fitting. Use each board as a flat shade surface at its marked height and ignore shadows from support hardware. Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Bed {k}" for k in "ABCD"}
ROLE_NAMES = (
    "Calibrated pole and sun shadow",
    "Upper horizontal shade board",
    "Lower shade board in check position",
    "Occupied retaining stop",
    "Nursery beds before boards are fitted",
)


def view(role: int) -> View:
    camera = POSES[f"{role:02d}"]
    return View(
        role,
        ROLE_NAMES[role - 1],
        tuple(camera["eye"]),
        tuple(camera["aim"]),
        36 / camera["focal_width"],
        filename=f"{role:02d}",
    )


def alternate_view(omit: int, role: int) -> View:
    source = view(role)
    index = 100 + 10 * omit + role
    return View(
        index,
        f"Alternate {omit} role {role}",
        source.eye,
        source.look_at,
        source.lens_mm,
        str(index),
    )


def alternate_views() -> tuple[View, ...]:
    return tuple(
        alternate_view(omit, role) for omit in range(1, 6) for role in range(1, 6)
    )


def geometry() -> Record:
    base = configuration()
    worlds = {"base": base}
    for omit in ("01", "02", "03", "04", "05"):
        worlds[omit] = alternative(base, omit)
    return {"worlds": worlds}
