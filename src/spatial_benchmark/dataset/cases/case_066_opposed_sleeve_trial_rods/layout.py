"""Exact fitted two-sleeve fixture and four finite candidate rods."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import layout

from .plates import observations

CASE_ID = "opposed_sleeve_trial_rods"
TITLE = "Closed-end reach and clearance through two fitted sleeves"
QUESTION = (
    "In the pictured test positions, which trial rods span both fitted sleeves end to "
    "end without touching either wall? "
    "Test one rod at a time. Select all that apply."
)
OPTIONS = {letter: f"Rod {letter}" for letter in "ABCD"}
ROD_FIELDS = ("x", "y0", "y1", "z0", "z1")
FIELDS = (
    *(letter + field for letter in "ABCD" for field in ROD_FIELDS),
    "near_in",
    "near_out",
    "near_radius",
    "far_in",
    "far_out",
    "far_radius",
    "far_y",
    "far_z",
)
BASE = dict(
    zip(
        FIELDS,
        (
            14,
            -1,
            5,
            0,
            3,
            14,
            1,
            -5,
            0,
            3,
            8,
            0,
            2,
            1,
            2,
            14,
            5,
            3,
            4,
            2,
            2,
            4,
            3,
            10,
            12,
            3,
            3,
            2,
        ),
        strict=True,
    )
)
TWIN = BASE | {"far_y": -3}
CONTROLS = {
    "omit_plan": (BASE | {"Ay1": 0}, ""),
    "omit_elevation": (BASE | {"Az0": 5}, ""),
    "omit_axial_faces": (BASE | {"far_in": 6, "far_out": 7}, "AC"),
    "omit_fitted_eccentric_mount": (TWIN, "B"),
}
Rod = tuple[int, int, int, int, int]
Sleeve = tuple[int, int, int, int, int]


def rod(state: dict[str, int], letter: str) -> Rod:
    return tuple(state[letter + field] for field in ROD_FIELDS)


def sleeves(state: dict[str, int]) -> tuple[Sleeve, Sleeve]:
    return (
        (state["near_in"], state["near_out"], 0, 0, state["near_radius"]),
        (
            state["far_in"],
            state["far_out"],
            state["far_y"],
            state["far_z"],
            state["far_radius"],
        ),
    )


def fits(
    shaft: Rod,
    sleeve: Sleeve,
    *,
    bounded: bool = True,
    inflation_in_twentieths: int = 7,
) -> bool:
    span, y0, y1, z0, z1 = shaft
    start, end, cy, cz, radius = sleeve
    if bounded and not 0 <= start < end <= span:
        return False

    def face_ok(at: int) -> bool:
        y = (y0 - cy) * span + (y1 - y0) * at
        z = (z0 - cz) * span + (z1 - z0) * at
        open_radius = 20 * radius - inflation_in_twentieths
        return 400 * (y**2 + z**2) < (open_radius * span) ** 2

    return face_ok(start) and face_ok(end)


def answer(state: dict[str, int]) -> str:
    result = []
    for letter in "ABCD":
        shaft = rod(state, letter)
        span, y0, y1, z0, z1 = shaft
        # A slab through an oblique solid cylinder projects an ellipse. Its
        # largest transverse semiaxis is below 7/20 for a shaft radius of 3/10.
        if not 36 * (span**2 + (y1 - y0) ** 2 + (z1 - z0) ** 2) < 49 * span**2:
            raise ValueError(
                "The rod's oblique cross-section exceeds its geometric bound."
            )
        sections = sleeves(state)
        sufficient = all(fits(shaft, s) for s in sections)
        necessary = all(fits(shaft, s, inflation_in_twentieths=0) for s in sections)
        if sufficient != necessary:
            raise ValueError(
                "The finite rod verdict is not certified by the clearance bounds."
            )
        if sufficient:
            result.append(letter)
    return "".join(result)


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
