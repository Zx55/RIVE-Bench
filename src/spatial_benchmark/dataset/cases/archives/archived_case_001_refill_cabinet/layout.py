"""Metric geometry and matched counterfactuals for the refill cabinet."""

from copy import deepcopy

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS


PAIR_CONTROL = "markers"
OMISSION_CONTROLS = {"caps": 1, "handles": 2, "markers": 3}


def geometry(control: str = PAIR_CONTROL) -> Record:
    base = {
        "blue_caps": [True, False, True, False],
        "round_handles": [False, True, True, False],
        "markers": {
            "A": [-1.32, -1.54],
            "B": [0.16, -0.69],
            "C": [-0.47, -0.95],
            "D": [0.47, -1.78],
        },
    }
    twin = deepcopy(base)
    if control == "caps":
        twin["blue_caps"][1], twin["blue_caps"][2] = (
            twin["blue_caps"][2],
            twin["blue_caps"][1],
        )
    elif control == "handles":
        twin["round_handles"][0], twin["round_handles"][2] = (
            twin["round_handles"][2],
            twin["round_handles"][0],
        )
    elif control == "markers":
        twin["markers"]["B"], twin["markers"]["D"] = (
            twin["markers"]["D"],
            twin["markers"]["B"],
        )
    else:
        raise ValueError(f"Unknown refill cabinet control {control}.")

    return {
        "control": control,
        "regions": [
            {
                "id": "refill-room",
                "name": "Laundry refill room",
                "corners": [[-3.15, -4.95], [3.15, 0.80]],
            }
        ],
        "cabinet": [[-1.88, 0.0, 0.0], [1.88, 0.76, 1.74]],
        "bay_dividers_x": [-1.8, -0.9, 0.0, 0.9, 1.8],
        "door_depth": 0.045,
        "aperture_width": 0.60,
        "cap_aperture_z": [1.355, 1.595],
        "handle_aperture_z": [0.64, 1.00],
        "canister_body_y": [0.245, 0.625],
        "canister_body_z": [0.25, 1.41],
        "cap_radius": 0.085,
        "cap_y": 0.355,
        "cap_z": [1.41, 1.515],
        "handle_y": 0.163,
        "handle_z": 0.82,
        "loop_major_radius": 0.121,
        "loop_minor_radius": 0.027,
        "tiles_xy": [0.45, 0.60],
        "marker_radius": 0.16,
        "marker_top_z": 0.001,
        "variants": dict(zip(VARIANTS, (base, twin), strict=True)),
    }


def centres(layout: Record) -> list[float]:
    dividers = layout["bay_dividers_x"]
    return [(left + right) / 2 for left, right in zip(dividers, dividers[1:])]


def world_verdicts(layout: Record) -> Record:
    verdicts = {}
    for variant, values in layout["variants"].items():
        qualifying = [
            index
            for index, (blue, loop) in enumerate(
                zip(values["blue_caps"], values["round_handles"], strict=True)
            )
            if blue and loop
        ]
        if len(qualifying) != 1:
            raise ValueError("The rendered cabinet must have exactly one target.")
        target = qualifying[0]
        x = centres(layout)[target]
        r = layout["marker_radius"]
        if any(y + r >= 0 for _, y in values["markers"].values()):
            raise ValueError(
                "The floor marks must lie entirely in front of the cabinet."
            )
        options = {
            letter: abs(x - mx) <= r for letter, (mx, _) in values["markers"].items()
        }
        answers = [letter for letter, crosses in options.items() if crosses]
        if len(answers) != 1:
            raise ValueError("Exactly one floor mark must cross the target bay ray.")
        verdicts[variant] = {
            "target_bay": target + 1,
            "options": options,
            "answer": answers[0],
        }
    return verdicts
