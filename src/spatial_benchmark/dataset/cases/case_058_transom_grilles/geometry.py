"""Check assembled projection components and explicit raster-control worlds."""

import json

from .paths import (
    END,
    ROOT,
    START,
    edges,
    forest,
    local_patch,
    mirror,
    path,
    some_patch,
)

DATA = json.loads((ROOT / "layout.json").read_text())
ORDER = "ABCD"
OTHER = {"A": "B", "B": "A", "C": "D", "D": "C"}
OTHER_ROW = dict(zip(ORDER, "CDAB", strict=True))
P = tuple[int, int]
Mask = set[P]


def mask(lines: list[str]) -> Mask:
    return {
        (x, y)
        for y, line in enumerate(lines)
        for x, char in enumerate(line)
        if char == "o"
    }


def seated(
    state: str,
) -> tuple[dict[str, Mask], dict[str, Mask], bool, dict[str, tuple[P, P]]]:
    front = {k: mask(v) for k, v in DATA["front"].items()}
    rear = {k: mask(v) for k, v in DATA["seated_rear"].items()}
    flipped = True
    rings = {k: (START, END) for k in ORDER}
    if state != "base":
        altered = DATA["controls"][state]
        part = altered["change"]
        if part in ("front", "rear"):
            cuts = (front if part == "front" else rear)[altered["bay"]]
            cuts.remove(tuple(altered["close"]))
            cuts.add(tuple(altered["reopen"]))
        elif part == "seating":
            flipped = altered["rear_reflect"]
        elif part == "rings":
            rings[altered["bay"]] = (START, tuple(altered["end"]))
        elif part != "detent":
            raise ValueError("Unknown authored geometric change.")
    return front, rear, flipped, rings


def survey_rear(rear: dict[str, Mask]) -> dict[str, Mask]:
    return {k: mirror(rear[OTHER[k]]) for k in ORDER}


def translated(state: str) -> bool:
    return state != "6"


def swap_rows(bank: dict[str, Mask]) -> dict[str, Mask]:
    return {bay: bank[OTHER_ROW[bay]] for bay in ORDER}


def reading(state: str) -> dict[str, object]:
    front, rear, flip, rings = seated(state)
    if any(not forest(m) for m in [*front.values(), *rear.values()]):
        raise ValueError(
            "Metal islands would detach from the physically pierced sheet."
        )
    same = rear if flip else survey_rear(rear)
    if translated(state):
        same = swap_rows(same)
    answers = ""
    results = {}
    for k in ORDER:
        s, t = rings[k]
        both = front[k] & same[k]
        if not {s, t} <= both:
            raise ValueError(
                "Every complete world must keep both rings visibly through-open."
            )
        available = path(both, s, t)
        if available:
            answers += k
        results[k] = {
            "common_cells": sorted(both),
            "both_ends_in_common_cores": True,
            "front_alone_path": path(front[k], s, t),
            "rear_alone_correctly_seated_path": path(same[k], s, t),
            "common_path": available,
            "reachable_from_first": sorted(some_patch(both, s)),
            "endpoint_pair": [s, t],
        }
    if not answers:
        raise ValueError("Each staged multiple-select world needs a true option.")
    return {
        "answer": answers,
        "rear_reflect": flip,
        "translated": translated(state),
        "patches": results,
    }


def margins() -> dict[str, object]:
    r, w = DATA["square_half_span_grid"], DATA["link_half_width_grid"]
    if not 0 < w < r < 0.5:
        raise ValueError(
            "Graph aperture pieces must be built with positive physical separation."
        )
    h = DATA["max_seat_shift_axis_grid"] + DATA["max_manufacture_face_error_grid"]
    p = DATA["grid_pitch_m"] * 1000
    if not h < min(w, 0.5 - r):
        raise ValueError(
            "Interval geometry might create a new link into a nominally closed cell."
        )
    return {
        "nominal_whole_link_width_mm": p * 2 * w,
        "retained_positive_link_width_mm": p * 2 * (w - h),
        "minimum_blocked_cell_edge_gap_mm": p * (0.5 - r - h),
        "minimum_diagonal_absent_path_corner_gap_mm": p * 2 * (0.5 - r - h),
        "core_halfwidth_after_guards_mm": p * (r - h),
    }


def audit() -> dict[str, object]:
    states = {k: reading(k) for k in ("base", *DATA["controls"])}
    base = states["base"]
    if (
        base["answer"] != "AB"
        or states["3"]["answer"] != DATA["independent_rival_answer"]
    ):
        raise ValueError("Main or posed-rival outcome drifted.")
    if any(x["answer"] == base["answer"] for s, x in states.items() if s != "base"):
        raise ValueError("Every alternate must change a verdict given all originals.")
    if not all(
        row["front_alone_path"] and row["rear_alone_correctly_seated_path"]
        for row in base["patches"].values()
    ):
        raise ValueError("An individual screen leaked an answer.")
    if (
        len(
            {
                (len(row["common_cells"]), edges(set(row["common_cells"])))
                for row in base["patches"].values()
            }
        )
        != 1
    ):
        raise ValueError(
            "Competing choices no longer have equal common opening counts."
        )
    front, rear, _, _ = seated("base")
    fitted = swap_rows(rear)
    shared = {k: front[k] & fitted[k] for k in ORDER}
    unions = {frozenset(front[k] | fitted[k]) for k in ORDER}
    if len(unions) != 1:
        raise ValueError("A union comparison can distinguish the four bays.")
    for endpoint in (START, END):
        for sheets, depth in ((front, 1), (fitted, 1), (shared, 2)):
            surroundings = {
                frozenset(local_patch(cells, endpoint, depth))
                for cells in sheets.values()
            }
            if len(surroundings) != 1:
                raise ValueError(
                    "The ring-local opening pattern distinguishes choices."
                )
    if any(len({len(m) for m in sheet.values()}) != 1 for sheet in (front, rear)):
        raise ValueError("Single-panel open-core counts differ.")
    return {
        "margins": margins(),
        "states": states,
        "single_panel_shortcut": "ABCD",
        "union_shortcut": "ABCD",
        "union_cells": sorted(next(iter(unions))),
        "intersection_local_signatures": {
            name: sorted(local_patch(shared["A"], endpoint, 2))
            for name, endpoint in (("start", START), ("end", END))
        },
        "unreflected_mounting_shortcut": states["3"]["answer"],
        "untranslated_mounting_shortcut": states["6"]["answer"],
    }


if __name__ == "__main__":
    receipt = audit()
    (ROOT / "metric-audit.json").write_text(json.dumps(receipt, indent=2) + "\n")
    for k, row in receipt["states"].items():
        print(k, row["answer"])
    print(receipt["margins"])
