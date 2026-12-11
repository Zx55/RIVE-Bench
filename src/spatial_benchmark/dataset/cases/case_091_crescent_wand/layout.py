"""The keyed wand, its permitted arc and the optional post heads."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "crescent_wand"
TITLE = "Inspection wand and catch posts"
QUERY = "post_heads_touched_by_wand"
QUESTION = (
    "Starting at the photographed mark, swing the docked wand in the visible guide to its stop. "
    "Which post heads touch the wand's tip shoe during the swing? Test each post on its own. "
    "Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Post {letter}" for letter in "ABCD"}
NAMES = (
    "Exposed underside",
    "Installed arc",
    "Head-height standards",
    "Catch-post coordinates",
    "Counterexample spare",
)
SOURCE = (1, 2, 3, 4)
CONTROL_ROLES = {
    11: (1, "twin"),
    12: (2, "omit_stop"),
    13: (3, "omit_height"),
    14: (4, "omit_post"),
}
GRID_MM = 100
SUM_RADII_MM = 34
BASE_POSTS = ((379, 111), (192, 256), (226, 226), (322, 220))
TOPS = (120, 120, 62, 120)
SHOE_BOTTOM = 102


def state(variant: str) -> Record:
    radius = 395 if variant == "twin" else 320
    positions = (*BASE_POSTS[:3], (256, 192)) if variant == "omit_post" else BASE_POSTS
    tops = (62, 62, 120, 62) if variant == "omit_height" else TOPS
    posts = [list(point) + [top] for point, top in zip(positions, tops, strict=True)]
    short = variant == "omit_stop"
    answer = "".join(
        letter
        for letter, (x, y, z) in zip("ABCD", posts, strict=True)
        if (radius - SUM_RADII_MM) ** 2 <= x * x + y * y <= (radius + SUM_RADII_MM) ** 2
        and (not short or y < x)
        and z >= SHOE_BOTTOM
    )
    return {
        "radius": radius,
        "short": short,
        "shoe_bottom": SHOE_BOTTOM,
        "posts": posts,
        "answer": answer,
    }


def geometry() -> Record:
    names = ("base", "twin", "omit_stop", "omit_height", "omit_post")
    return {
        "sum_radii_mm": SUM_RADII_MM,
        "states": {name: state(name) for name in names},
    }


def role_for(variant: str, number: int) -> tuple[int, str]:
    return CONTROL_ROLES.get(number, (number, variant))


def view(number: int) -> View:
    role, _ = role_for("base", number)
    suffix = " control" if number in CONTROL_ROLES else ""
    return View(number, NAMES[role - 1] + suffix, (0, 0, 13), (0, 0, 0), 50)
