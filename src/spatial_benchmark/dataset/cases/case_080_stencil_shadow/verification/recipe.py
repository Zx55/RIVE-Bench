"""Audit the native cast shadow, registered coordinates, and corner coverage."""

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
    geometry,
    population,
    project,
    sample_position,
)

VERDICTS = {"base": "A", "twin": "B", "smaller_disc": "C", "swapped_samples": "C"}
SHADOW = "Fitted opaque stencil"
BANDS = {
    "rim_mm": [178, 182],
    "socket_shift": [1434, 1446],
    "base_center": [246, 254],
    "base_shadow_radius": [267, 273],
    "twin_center": [121, 129],
    "twin_shadow_radius": [222, 228],
    "tile_half": [70, 74],
    "tile_xy_error_mm": 4,
    "emitter_and_thickness_mm": 15,
}


def labels(_world: Record) -> dict[str, str]:
    return {v: VERDICTS[v] for v in ("base", "twin")}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError("The optical receipt must use the approved fixture positions.")
    pictures = {(r["variant"], r["view"]): r for r in world["captures"]}
    expected = {("base", n) for n in (*PUBLIC, *CONTROLS)} | {
        ("twin", n) for n in PUBLIC
    }
    if set(pictures) != expected or len(pictures) != len(world["captures"]):
        raise ValueError(
            "The three source roles and alternate fixture states must all be captured."
        )
    for (variant, n), row in pictures.items():
        kind = population(variant, n)
        state = layout["worlds"][kind]
        role = n % 10
        f = row["findings"]
        if (
            f["role"] != role
            or f["world"] != kind
            or f["device"] != "CPU"
            or f["source_xyz_mm"]
            != [
                round(1000 * layout["lit_socket_x"]),
                0,
                round(1000 * layout["lamp_height"]),
            ]
            or f["source_radius_mm"] != round(1000 * layout["emitter_radius"])
            or f["old_shadow_mm"]
            != [round(1000 * v) for v in project(state, layout["lit_socket_x"])]
            or f["new_shadow_mm"]
            != [round(1000 * v) for v in project(state, layout["empty_socket_x"])]
        ):
            raise ValueError(f"Wrong physically cast shadow at {variant}/{n}.")
        hits = f["visible_mesh"]
        for mark, mesh in hits.items():
            if (
                mark.startswith("guide_")
                and mesh != mark.removeprefix("guide_") + " guide and shoe"
            ):
                raise ValueError("A shared guide foot or shoe is occluded.")
        if role == 1 and (
            hits["disc_left"] != SHADOW
            or hits["disc_right"] != SHADOW
            or hits["lit_socket"] != "Installed light socket"
            or hits["empty_socket"] != "Empty alternate socket"
        ):
            raise ValueError(
                "The actual stencil and two sockets must be independently visible."
            )
        if role == 2:
            for side in (-1, 1):
                if f["old_radial_shadow_rays"][f"{side}/-0.015"] != [SHADOW] * 7:
                    raise ValueError(
                        "The whole full-umbra measurement must lie behind the actual stencil."
                    )
                if f["old_radial_shadow_rays"][f"{side}/0.015"] != [None] * 7:
                    raise ValueError("The physical outside edge is obstructed.")
        if role == 3:
            rays = f["moved_square_rays"]
            verdict = [
                k
                for k, corners in rays.items()
                if all(q == [SHADOW] * 7 for q in corners)
            ]
            if verdict != [VERDICTS["twin" if kind == "low_disc" else kind]]:
                raise ValueError(
                    "The evaluated moved emitter rays disagree with whole square coverage."
                )
            for key, corners in rays.items():
                if hits[f"square_{key}"] != f"Painted square {key}":
                    raise ValueError("A sample footprint is occluded.")
                if any(o not in (SHADOW, None) for corner in corners for o in corner):
                    raise ValueError("Other scene geometry shades a queried boundary.")
    return [
        "The two same-height socket mounts and the opaque fitted stencil are visible above the same colored guide posts.",
        "The active light is a native point emitter with 8 mm source radius. All stencil edge witnesses inside the certificate band are in umbra. Samples outside the band receive the emitter directly.",
        "The top camera role and the floor roles share x orientation and the corresponding colored uprights. All four full floor tiles are visible.",
        "Every candidate tile corner was checked by a ray toward the alternate emitter center and toward six points on its surface. No opaque support or neighboring object intersects the relevant rays.",
        "For same-height sockets the projection magnifies the stencil by the same factor. Translating the emitter shifts the ground center oppositely by the magnification minus one, with the same radius.",
    ]


def scale(p: Record, a: str, b: str, span: float) -> float:
    return span / (p[b][0] - p[a][0])


def in_range(value: float, bounds: list[int]) -> bool:
    return bounds[0] <= value <= bounds[1]


def source(root: Path, layout: Record, world: Record) -> Record:
    e = read_json(root / "observations.json")
    if (
        e["inputs_sha256"] != sha((root / "inputs.json").read_bytes())
        or e["bands_mm"] != BANDS
    ):
        raise ValueError("The measured RGB dimensions refer to another packet.")
    saved = {(row["variant"], row["view"]): row for row in world["captures"]}
    for variant, rows in original_images(root).items():
        if tuple(row["view"] for row in rows) != SOURCE:
            raise ValueError(
                "The stencil, original shadow and sample map are all required."
            )
        seeing = e["variants"][variant]
        for row in rows:
            n = row["view"]
            found = saved[variant, n]
            mark = seeing["views"][str(n)]
            if row["sha256"] != mark["sha256"] or row["sha256"] != found["sha256"]:
                raise ValueError("The native color/shape measurement changed.")
            if set(mark["pixels"]) != set(found["findings"]["pixels"]):
                raise ValueError("The visual witness set is incomplete.")
            for key, p in found["findings"]["pixels"].items():
                if (
                    max(abs(a - b) for a, b in zip(p, mark["pixels"][key], strict=True))
                    > 3
                ):
                    raise ValueError(f"Check {key} in {variant}/{n}.")
        upper = seeing["views"]["1"]["pixels"]
        floor = seeing["views"]["2"]["pixels"]
        tile = seeing["views"]["3"]["pixels"]
        u = scale(upper, "guide_cream", "guide_blue", 820)
        f = scale(floor, "guide_cream", "guide_blue", 820)
        t = scale(tile, "guide_brick", "guide_cream", 770)
        rim = (upper["disc_right"][0] - upper["disc_left"][0]) * u / 2 + 4
        shift = (upper["empty_socket"][0] - upper["lit_socket"][0]) * u
        audit = seeing["native_shadow"]
        if (
            audit["rgb_sha256"] != seeing["views"]["2"]["sha256"]
            or min(audit["edge_contrast"]) < 18
        ):
            raise ValueError("The actual native shadow contrast is not strong enough.")
        left, right = audit["mid_edge_x"]
        if (
            max(
                abs(left - floor["shadow_left"][0]),
                abs(right - floor["shadow_right"][0]),
            )
            > 3
        ):
            raise ValueError("A cast shadow edge falls outside the measured band.")
        radius = (right - left) * f / 2
        center = -175 + ((left + right) / 2 - floor["guide_cream"][0]) * f
        measured = {
            "rim_mm": rim,
            "socket_shift": shift,
            f"{variant}_center": center,
            f"{variant}_shadow_radius": radius,
        }
        if not all(in_range(v, BANDS[key]) for key, v in measured.items()):
            raise ValueError(
                f"The guide-normalized measurement leaves its admissible band: {measured}."
            )
        for key, sample in layout["samples"].items():
            x, y = tile[f"square_{key}"]
            x_mm = -175 + (x - tile["guide_cream"][0]) * t
            y_mm = 570 + (tile["guide_cream"][1] - y) * t
            if (
                max(
                    abs(x_mm - 1000 * sample["center"][0]),
                    abs(y_mm - 1000 * sample["center"][1]),
                )
                > 4
            ):
                raise ValueError(
                    "The sample centers are outside their measured registration."
                )
    return e


def term(values: list[object]) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def proofs(layout: Record, answers: dict[str, str], _obs: Record) -> list[str]:
    if answers != labels({}):
        raise ValueError("The bound shade outcomes disagree.")
    statements = ["open StencilShadow"]
    for variant, label in VERDICTS.items():
        mode = layout["worlds"][
            population(variant, 1) if variant in ("base", "twin") else variant
        ]
        c, r = project(mode, layout["lit_socket_x"])
        samples = term(
            [
                term(
                    [
                        *(round(1000 * v) for v in sample_position(mode, key)),
                        round(1000 * layout["square_half_side"]),
                    ]
                )
                for key in OPTIONS
            ]
        )
        shift = 1000 * (layout["empty_socket_x"] - layout["lit_socket_x"])
        tag = f"stencil_{variant}"
        receipt = term(
            [
                round(c * 1000),
                round(r * 1000),
                round(mode["radius"] * 1e6),
                round(shift),
                samples,
            ]
        )
        statements.append(f"def {tag} : Optics := {receipt}")
        for i, key in enumerate(OPTIONS):
            q = f"Covered {tag} {i}"
            statements.append(
                theorem(
                    f"{tag}_exact_{key.lower()}",
                    q if key == label else "¬ " + q,
                    "by unfold Covered covered; decide",
                )
            )
        statements.append(
            theorem(
                f"{tag}_gt",
                f"Covered {tag} {list(OPTIONS).index(label)}",
                f"{tag}_exact_{label.lower()}",
            )
        )
    statements.extend(
        [
            theorem(
                "stencil_same_old_shape",
                "stencil_base.oldCenter = stencil_smaller_disc.oldCenter ∧ stencil_base.oldRadius = stencil_smaller_disc.oldRadius",
            ),
            theorem(
                "stencil_same_outline_alt_height",
                "stencil_base.rimMicrons = stencil_twin.rimMicrons ∧ shadowX stencil_base ≠ shadowX stencil_twin",
            ),
            theorem(
                "stencil_same_optics_alt_tiles",
                "shadowX stencil_base = shadowX stencil_swapped_samples",
            ),
        ]
    )
    return statements


def option_proofs(options: Record, answers: dict[str, str], _obs: Record) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four color footprints must retain their order.")
    statements = []
    clauses = (".1", ".2.1", ".2.2.1", ".2.2.2")
    for variant, label in answers.items():
        tag = f"stencil_{variant}"
        high = variant == "base"
        mode = "true" if high else "false"
        rule = "nominalHigh" if high else "nominalLow"
        whole = "highAll" if high else "lowAll"
        head = f"∀ w : Optics, Seen {mode} w → "
        z = list(options).index(label)
        from_cover = f"(shadowX w) (w.oldRadius-15) (w.samples.at {z})"
        statements.extend(
            [
                theorem(
                    f"{tag}_visible",
                    f"Seen {mode} {tag}",
                    "by unfold Seen shape band; decide",
                ),
                theorem(
                    f"{tag}_source",
                    head + f"Covered w {z}",
                    f"by intro w h; exact ({rule} w h){clauses[z]}",
                ),
                theorem(
                    f"{tag}_umbra",
                    head + f"covered {from_cover}",
                    f"by intro w h; exact ({whole} w h){clauses[z]}",
                ),
            ]
        )
        for j, key in enumerate(options):
            claim = f"Covered w {j}"
            if key == label:
                p = f"{tag}_source"
            else:
                claim = "¬ " + claim
                p = f"by intro w h; exact ({rule} w h){clauses[j]}"
            statements.append(theorem(option_name(tag, key), head + claim, p))
    return statements


RECIPE = Recipe(
    QUERY,
    "stencil",
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
