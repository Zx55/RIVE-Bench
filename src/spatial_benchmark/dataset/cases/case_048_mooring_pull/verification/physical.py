"""Check real route envelopes and static replacement coefficients for every world."""

from math import hypot
from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_048_mooring_pull.geometry import (
    at,
    cone_results,
    sum_pull,
)


def cross(u: tuple[float, float], v: tuple[float, float]) -> float:
    return u[0] * v[1] - u[1] * v[0]


def physical_world(scene: Record) -> Record:
    rz = scene["origin"][2]
    pull = sum_pull(scene)
    weight = hypot(*pull)
    third = tuple(-1.82 * value / weight for value in pull)
    hidden_front_x = abs(0.073 * third[0] / third[1])
    component_clearance = {
        "rope_top_below_collar_m": 1.016 - rz - 0.018,
        "rear_ray_through_center_slot_m": 0.22 - hidden_front_x - 0.022,
        "rear_ray_to_outer_shell_side_m": 2.222 - abs(third[0]) - 0.022,
        "rear_pull_to_end_wall_m": 2.90 - abs(third[1]) - 0.022,
        "under_twin_stack_to_tower_base_m": 0.526 - 0.0625 - 0.076,
    }
    for name, track in scene["guides"].items():
        x, y = at(track["angle"], track["radius"])
        # For each approach that reaches a station with the divider in place,
        # its closest pass occurs at the divider's first edge or first post.
        if y >= 0.50:
            bend = abs(x / y)
            tolerance = max(0.018, 0.018 * hypot(1, bend))
            component_clearance[f"{name}_to_divider_panel_m"] = (
                0.505 * bend - 0.0375 - tolerance
            )
            if y >= 0.648:
                component_clearance[f"{name}_to_first_divider_foot_m"] = (
                    0.648 * bend - 0.055 - tolerance
                )

    if min(component_clearance.values()) <= 0 or third[1] >= 0:
        raise ValueError("An old cable touches an unintended obstacle.")

    options = {}
    for name, pair in scene["cleat_pairs"].items():
        a, b = (at(corner[0]) for corner in pair)
        d = cross(a, b)
        p, q = cross(pull, b) / d, cross(a, pull) / d
        if d <= 0:
            raise ValueError("The cleat pair is not a positively ordered sector.")
        net = [p * a[k] + q * b[k] - pull[k] for k in range(2)]
        if max(abs(v) for v in net) > 1e-9:
            raise ValueError(
                "Computed cleat tensions do not balance in the common frame."
            )
        options[name] = {
            "needed_tensions_in_block_units": [p, q],
            "both_positive": p > 0 and q > 0,
        }
    expected = [name for name, row in options.items() if row["both_positive"]]
    if expected != cone_results(scene, pull)["answer"]:
        raise ValueError("The geometric cones and explicit positive tensions disagree.")
    return {
        "required_hidden_tension_block_units": weight,
        "hidden_cord_endpoint_m": third,
        "old_net_force_block_units": [0, 0],
        "obstacle_margins": component_clearance,
        "options": options,
        "options_with_two_positive_tensions": expected,
    }
