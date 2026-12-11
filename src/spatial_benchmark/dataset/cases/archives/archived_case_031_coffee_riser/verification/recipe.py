"""Verify the photographed foot registration and the four complete cap boundaries."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    CONTROLS,
    OPTIONS,
    PUBLIC,
    QUERY,
    SOURCE,
    cutout,
    geometry,
    population,
)

VERDICTS = {"base": "D", "twin": "B", "opposite_cutout": "B"}
WINDOW = [100, 400, -80, 188]
CAP_READINGS = {
    "A": [365, 61, 73],
    "B": [-225, -64, 50],
    "C": [-300, 149, 56],
    "D": [225, 64, 50],
}


def labels(_world: Record) -> dict[str, str]:
    return {variant: VERDICTS[variant] for variant in ("base", "twin")}


def mm(values: list[float] | tuple[float, ...]) -> list[int]:
    return [round(1000 * x) for x in values]


def measures(layout: Record) -> dict[str, list[int]]:
    return {
        key: mm([*cap["center"], cap["radius"]]) for key, cap in layout["caps"].items()
    }


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError("The rendered counter is not the reviewed geometry.")
    by_role = {(row["variant"], row["view"]): row for row in world["captures"]}
    expected = {("base", n) for n in (*PUBLIC, *CONTROLS)} | {
        ("twin", n) for n in PUBLIC
    }
    if set(by_role) != expected or len(by_role) != len(world["captures"]):
        raise ValueError("The native camera controls are incomplete.")
    for (variant, n), row in by_role.items():
        kind = population(variant, n)
        info = row["findings"]
        mode = layout["worlds"][kind]
        role = n % 10
        if (
            info["case_world"] != kind
            or info["role"] != role
            or info["device"] != "CPU"
            or any(
                info[key] != mode[key] for key in ("panel_degrees", "imprint_degrees")
            )
        ):
            raise ValueError(
                f"Capture {variant}/{n} conflicts with its recorded physical state."
            )
        hits = info["visible_mesh"]
        if role == 2:
            visible = {f"foot_{j}": "Rubber feet" for j in range(1, 5)} | {
                f"opening_{side}_{end}": "Tipped coffee riser and opening"
                for side in ("near", "far")
                for end in ("left", "right")
            }
            if hits != visible or info["opening_ray_clear"] is not True:
                raise ValueError(
                    "The underside captures need four visible feet and a clear slot."
                )
        else:
            material = (
                "Sink-side old foot impressions"
                if role == 1
                else "Neighboring appliance marks"
            )
            marks = {f"imprint_{j}": material for j in range(1, 5)}
            if role == 1:
                marks |= {"sink_rim": "Sink bowl and plumbing"} | {
                    f"{p}_{k}": f"Flush service cap {k}"
                    for k in OPTIONS
                    for p in ("cap", "left", "right")
                }
            if hits != marks:
                raise ValueError(
                    "The old marks or colored cap boundaries are not visible."
                )
    x0, x1, y0, y1 = layout["riser"]["outer"]
    if round(1000 * (x1 - x0)) != 1180 or round(1000 * (y1 - y0)) != 640:
        raise ValueError(
            "The protected rectangular footprint must fix the long orientation."
        )
    m = layout["riser"]["foot_radius"] - 0.004
    for u, v in layout["riser"]["feet"]:
        if min(u - x0, x1 - u, v - y0, y1 - v) < m:
            raise ValueError("A rubber foot would leave the riser.")
        for orientation in (0, 180):
            lo, hi, bottom, top = cutout(orientation)
            if all((u + m > lo, u - m < hi, v + m > bottom, v - m < top)):
                raise ValueError("A foot would intrude into an authored opening.")
    return [
        "The old sink-side silhouette resolves the long axis. Its four distinct rubber marks belong to the stated prior pose.",
        "Visible mesh rays check the exact four tipped feet, the four lower opening corners, the whole color cap row and the sink rim.",
        "The aperture is a straight-sided rectangular pass-through congruent at both ends. The central evaluated mesh ray is open in each state.",
        "Each cap is a circle in the counter plane. Its four coordinate extrema determine whole-disc inclusion under the rectangular aperture.",
    ]


def source(root: Path, layout: Record, world: Record) -> Record:
    evidence = read_json(root / "observations.json")
    if evidence["inputs_sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError(
            "The observed riser and mark landmarks refer to another source."
        )
    if (
        evidence["window_mm"] != WINDOW
        or evidence["caps_mm"] != CAP_READINGS
        or mm(layout["riser"]["cutout"]) != WINDOW
        or measures(layout) != CAP_READINGS
    ):
        raise ValueError(
            "Window and whole-cap intervals need the same reference scale."
        )
    found = {(r["variant"], r["view"]): r for r in world["captures"]}
    for variant, rows in original_images(root).items():
        if tuple(row["view"] for row in rows) != SOURCE:
            raise ValueError("The sink-side and underside originals are both needed.")
        scene = evidence["variants"][variant]
        for row in rows:
            n = row["view"]
            annotation = scene["views"][str(n)]
            saved = found[variant, n]
            if (
                annotation["sha256"] != row["sha256"]
                or saved["sha256"] != row["sha256"]
            ):
                raise ValueError(
                    "The foot registration changed under the observed landmarks."
                )
            for key, p in saved["findings"]["pixels"].items():
                if (
                    key in annotation["pixels"]
                    and max(
                        abs(a - b)
                        for a, b in zip(p, annotation["pixels"][key], strict=True)
                    )
                    > 8
                ):
                    raise ValueError(
                        f"The precise {key} mark is misplaced at {variant}/{n}."
                    )
        f = found[variant, 1]["findings"]["pixels"]
        center = (f["imprint_1"][0] + f["imprint_2"][0]) / 2
        projected_sign = 1 if f["imprint_4"][0] > center else -1
        if projected_sign * 335 != scene["mark_inset_x_mm"]:
            raise ValueError(
                "The photograph and attached inboard foot have opposite headings."
            )
    return evidence


def term(values: list[object]) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def proofs(layout: Record, answers: dict[str, str], _obs: Record) -> list[str]:
    if answers != labels({}):
        raise ValueError("The registered-world cap labels disagree.")
    caps = term([term(row) for row in measures(layout).values()])
    result = ["open CoffeeRiser", f"def riser_caps : Caps := {caps}"]
    for name, letter in VERDICTS.items():
        mode = layout["worlds"][
            population(name, 1) if name in ("base", "twin") else name
        ]
        angle = "true" if mode["imprint_degrees"] == 180 else "false"
        plate = term(mm(cutout(mode["panel_degrees"])))
        tag = f"riser_{name}"
        result.append(f"def {tag} : World := ⟨{angle}, {plate}, riser_caps⟩")
        for i, option in enumerate(OPTIONS):
            clause = f"CapFits {tag} {i}"
            result.append(
                theorem(
                    f"{tag}_exact_{option.lower()}",
                    clause if option == letter else "¬ " + clause,
                    "by unfold CapFits enclosed; decide",
                )
            )
        result.append(
            theorem(
                f"{tag}_gt",
                f"CapFits {tag} {list(OPTIONS).index(letter)}",
                f"{tag}_exact_{letter.lower()}",
            )
        )
    result.extend(
        [
            theorem(
                "riser_original_axis",
                "∀ q : Fin 4, 1170 ≤ widthOf q → q = 0 ∨ q = 2",
                "patchLimits",
            ),
            theorem(
                "riser_ochre_center_passes",
                "(100:Int) ≤ 365 ∧ 365 ≤ 400 ∧ -80 ≤ 61 ∧ 61 ≤ 188",
            ),
            theorem("riser_ochre_edge_fails", "(400:Int) < 365 + 73"),
            theorem(
                "riser_reversed_marks", "insetMark riser_base ≠ insetMark riser_twin"
            ),
            theorem(
                "riser_same_marks_other_slot",
                "insetMark riser_base = insetMark riser_opposite_cutout",
            ),
        ]
    )
    return result


def option_proofs(
    options: Record, answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The native colors must remain bound to the same ordered options."
        )
    statements = []
    for variant, answer in answers.items():
        tag = f"riser_{variant}"
        inset = evidence["variants"][variant]["mark_inset_x_mm"]
        rule = "fromRight" if inset > 0 else "fromLeft"
        path = ".2.2.2" if answer == "D" else ".2.1"
        base_paths = (".1", ".2.1", ".2.2.1", ".2.2.2")
        head = f"∀ w : World, Seen ({inset}) w → "
        statements.extend(
            [
                theorem(
                    f"{tag}_readable",
                    f"Seen ({inset}) {tag}",
                    "by unfold Seen reading near; decide",
                ),
                theorem(
                    f"{tag}_source",
                    head + f"CapFits w {list(options).index(answer)}",
                    f"by intro w h; exact ({rule} w h){path}",
                ),
            ]
        )
        for i, (key, path) in enumerate(zip(options, base_paths, strict=True)):
            question = f"CapFits w {i}"
            if key == answer:
                fn = f"{tag}_source"
            else:
                question = "¬ " + question
                fn = f"by intro w h; exact ({rule} w h){path}"
            statements.append(theorem(option_name(tag, key), head + question, fn))
    return statements


RECIPE = Recipe(
    QUERY,
    "riser",
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
