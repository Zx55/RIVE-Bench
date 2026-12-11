"""Freeze the prism observations and emit exact rational-enclosure certificates."""

from json import dumps, loads
from math import hypot, isclose
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_045_prism_cradle.layout import (
    CORE,
    OPTIONS,
    PHASE_ID,
    PHASES,
    PORTS,
    PRIMARY_TWIN,
    QUERY,
    REFERENCE,
    Record,
    geometry,
    role_state,
)
from spatial_benchmark.dataset.cases.case_045_prism_cradle.optics import (
    make_wedges,
    ray_report,
)
from .rgb import SCALE, exact_triangle, read_packet, triangle_determinant

PREFIX = "prism_cradle"
STATES = {"base": "base", "twin": PRIMARY_TWIN}


def validate_finite_scene(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError(
            "The frozen model or capture stage differs from the staged prism fixture."
        )
    for key, node in layout["worlds"].items():
        for phase in PHASES:
            expected = ray_report(layout, node, phase)
            archived = world["finite_optics"][key][phase]
            if archived["affine_beam_witness_count"] != 5:
                raise ValueError(
                    "Require a convex square guard around the full finite beam footprint."
                )
            for name, port in expected["ports"].items():
                actual = archived["ports"][name]
                if (
                    actual["primary_hit_xyz_mm"] != port["primary_hit_xyz_mm"]
                    or actual["finite_bundle_guard"] != port["finite_bundle_guard"]
                    or actual["uncoated_specular_ghost_fraction_upper"] > 1e-5
                ):
                    raise ValueError("The archived optical trace changed.")
    for capture in world["captures"]:
        role, state = role_state(capture["variant"], capture["view"])
        row = capture["findings"]
        if (
            (row["role"], row["world"]) != (role, state)
            or row["camera_type"] != "ORTHO"
            or row["render_engine"] != "CYCLES"
            or row["render_device"] != "CPU"
        ):
            raise ValueError(
                "One capture lacks the reviewed keyed CPU optical geometry."
            )
        if role in PHASE_ID:
            phase = PHASE_ID[role]
            node = layout["worlds"][state]
            finite = world["finite_optics"][state][phase]
            for port, shape in make_wedges(layout, node, phase).items():
                exported = row["bank"]["glass_vertices_mm"][port]
                if any(
                    not isclose(a, b, abs_tol=0.00015)
                    for p, q in zip(exported, shape.corners(), strict=True)
                    for a, b in zip(p, q, strict=True)
                ):
                    raise ValueError(
                        "A six-faced glass mesh differs from the intersected ray planes."
                    )
            if role in (2, 4, 7):
                if not all(
                    row["chassis"][name]
                    for name in ("shell_objects", "reference_divider", "aperture_plate")
                ):
                    raise ValueError(
                        "The collimators require their solid housing and finite aperture baffles."
                    )
                for pane, port in (
                    ("main", node["active_port"]),
                    ("reference", REFERENCE),
                ):
                    expected = finite["ports"][port]["primary_hit_xyz_mm"]
                    if row["receiver"][f"spot_{pane}_xyz"] != expected:
                        raise ValueError(
                            "The detector intensity center diverged from the actual optical path."
                        )
            if role == 7:
                guard = row["camera_view_volume"]["projected_world_box"]
                if max(guard["main_guard_begin"][0], guard["main_guard_end"][0]) >= -1:
                    raise ValueError(
                        "The reference-side crop now intersects the main prism or receiver field."
                    )
    return [
        "CPU Cycles captures use finite glass faces shared with the Snell propagation, with opaque chamber, divider, and drilled ray stops checked in the registered world.",
        "All four corners of a 0.44 mm input square and its central ray preserve the same convex face sequence. Baffle and screen footprints follow by affine bounds.",
        "For all variants the direct ray clears its bore by more than 2.8 mm including a 0.5 mm allowance. Every reflected forward bundle is separated from every bore by more than 6.2 mm.",
        "The receiver material evaluates an isotropic opal diffuser point spread profile at the actual primary hit. Uncoated specular wedge reflection bounds were traced through the baffle.",
        "The cropped reference shot excludes the entire main chamber and receiving field by its orthographic left plane.",
    ]


def world_metrics(layout: Record, state: str) -> Record:
    node = layout["worlds"][state]
    point = layout["port_centers"][node["active_port"]]
    triangles = {
        key: exact_triangle(value) for key, value in node["foot_triangles"].items()
    }
    margin = {}
    for name, t in triangles.items():
        margin[name] = min(
            triangle_determinant(a, b, point) / hypot(b[0] - a[0], b[1] - a[1])
            for a, b in zip(t, t[1:] + t[:1], strict=True)
        )
    clearance = {
        key: [
            SCALE * (layout["bore_offsets_mm"][key] + node["clearance_detent"]),
            SCALE * layout["collar_radius_mm"],
            SCALE * layout["bore_radii_mm"][key],
        ]
        for key in OPTIONS
    }
    answer = "".join(
        key
        for key, (offset, collar, bore) in clearance.items()
        if margin[key] > 0 and abs(offset) + collar < bore
    )
    deviations = {}
    for phase in PHASES:
        rows = ray_report(layout, node, phase)["ports"]
        deviations[phase] = {}
        for name in PORTS:
            start = layout["port_centers"][name]
            end = rows[name]["primary_hit_xyz_mm"][:2]
            difference = [
                round(SCALE * (q - p)) for p, q in zip(start, end, strict=True)
            ]
            if any(
                abs(SCALE * (q - p) - v) > 1e-4
                for p, q, v in zip(start, end, difference, strict=True)
            ):
                raise ValueError(
                    "Ray output is beyond the declared world quantization."
                )
            deviations[phase][name] = difference
    return {
        "answer": answer,
        "signed_edge_margin_mm": margin,
        "port": node["active_port"],
        "centers": {
            key: [round(v * SCALE) for v in value]
            for key, value in layout["port_centers"].items()
        },
        "deviations": deviations,
        "triangles": {
            key: [[round(v * SCALE) for v in point] for point in shape]
            for key, shape in triangles.items()
        },
        "clearance": clearance,
    }


def labels(world: Record) -> dict[str, str]:
    return {
        variant: world_metrics(world["authored_layout"], state)["answer"]
        for variant, state in STATES.items()
    }


def interval_add(a: list[int], b: list[int]) -> list[int]:
    return [a[0] + b[0], a[1] + b[1]]


def interval_sub(a: list[int], b: list[int]) -> list[int]:
    return [a[0] - b[1], a[1] - b[0]]


def interval_mul(a: list[int], b: list[int]) -> list[int]:
    values = [x * y for x in a for y in b]
    return [min(values), max(values)]


def direct_determinant_bound(
    first: list[list[int]], second: list[list[int]], third: list[list[int]]
) -> list[int]:
    ax, ay = first
    bx, by = second
    cx, cy = third
    return interval_sub(
        interval_mul(interval_sub(bx, ax), interval_sub(cy, ay)),
        interval_mul(interval_sub(by, ay), interval_sub(cx, ax)),
    )


def determinant_bound(
    first: list[list[int]], second: list[list[int]], third: list[list[int]]
) -> list[int]:
    # A cyclic change of origin preserves the signed edge determinant.
    # Intersect the three independently safe coordinate enclosures.
    spans = [
        direct_determinant_bound(a, b, c)
        for a, b, c in (
            (first, second, third),
            (second, third, first),
            (third, first, second),
        )
    ]
    return [max(lo for lo, _hi in spans), min(hi for _lo, hi in spans)]


def certified_metrics(reading: Record) -> Record:
    active = reading["active"]
    accepted = {}
    for phase, row in reading["optics"].items():
        ports = []
        for name in PORTS:
            reach = [
                interval_add(a, b)
                for a, b in zip(row["input"][name], row["deviation"][name], strict=True)
            ]
            if all(
                max(a, c) <= min(b, d)
                for (a, b), (c, d) in zip(reach, row["observed"], strict=True)
            ):
                ports.append(name)
        accepted[phase] = ports
    if [
        name for name in PORTS if all(name in ports for ports in accepted.values())
    ] != [active]:
        raise ValueError("Outward rounding broke the unique port constraint.")

    verdicts = {}
    for option, row in reading["cradles"].items():
        triangle = row["feet"]
        point = row["port"][active]
        sides = [
            determinant_bound(a, b, point)
            for a, b in zip(triangle, triangle[1:] + triangle[:1], strict=True)
        ]
        area = determinant_bound(*triangle)
        proven_true = all(lo > 0 for lo, _hi in (area, *sides))
        proven_false = any(hi <= 0 for _lo, hi in sides)
        if proven_true == proven_false:
            raise ValueError(
                f"Unable to certify the whole uncertainty range for cradle {option}: {sides}."
            )
        cl = reading["clearance"]["options"][option]
        offset, collar, bore = (cl[field] for field in ("offset", "collar", "bore"))
        max_abs = max(abs(offset[0]), abs(offset[1]))
        min_abs = (
            0 if offset[0] <= 0 <= offset[1] else min(abs(offset[0]), abs(offset[1]))
        )
        clear = max_abs + collar[1] < bore[0]
        clips = min_abs + collar[0] >= bore[1]
        if clear == clips:
            raise ValueError(f"Unresolved collar clearance for cradle {option}: {cl}")
        verdicts[option] = {
            "inside": proven_true,
            "clear": clear,
            "clearance_margin_tenths_mm": [
                bore[0] - max_abs - collar[1],
                bore[1] - min_abs - collar[0],
            ],
            "area": area,
            "edge_determinants": sides,
        }
    return reading | {
        "allowed_ports_by_phase": accepted,
        "option_verdicts": verdicts,
        "answer": "".join(
            option
            for option in OPTIONS
            if verdicts[option]["inside"] and verdicts[option]["clear"]
        ),
    }


def source(root: Path, layout: Record, world: Record) -> Record:
    result = {}
    captures = {(r["variant"], r["view"]): r for r in world["captures"]}
    records = {}
    for variant, listing in original_images(root).items():
        if [record["view"] for record in listing] != list(CORE):
            raise ValueError(
                "Core originals require all seven independent source roles."
            )
        records[variant] = {}
        for row in listing:
            capture = captures[variant, row["view"]]
            if capture["sha256"] != row["sha256"]:
                raise ValueError(
                    "Source pixels lack a matching evaluated-camera receipt."
                )
            records[variant][row["view"]] = (image_path(root, row["path"]), capture)

    controls = root / "private/control-originals"
    if controls.is_dir():
        for capture in world["captures"]:
            if capture["view"] < 10 or capture["findings"]["role"] not in CORE:
                continue
            state, role = [capture["findings"][key] for key in ("world", "role")]
            path = controls / state / f"{role:02d}.png"
            if sha(path.read_bytes()) != capture["sha256"]:
                raise ValueError("An archived omission-control original changed.")
            records.setdefault(state, {})[role] = (path, capture)

    for variant, rows in records.items():
        points = {role: capture["findings"] for role, (_path, capture) in rows.items()}
        paths = {role: path for role, (path, _capture) in rows.items()}
        reads = {
            f"within_{radius}px": certified_metrics(read_packet(paths, points, radius))
            for radius in (2, 3)
        }
        actual = world_metrics(layout, STATES.get(variant, variant))
        if any(
            node["answer"] != actual["answer"] or node["active"] != actual["port"]
            for node in reads.values()
        ):
            raise ValueError("Source measurements disagree with the world geometry.")
        result[variant] = reads
    return loads(
        dumps(
            {
                "readings": result,
                "provenance": {
                    "optical_amber": [1, 2],
                    "optical_teal": [3, 4],
                    "foot_triangles": [5, 6],
                    "clearance": [8],
                },
                "assumptions": [
                    "One common active emitting port across the two banks. Each glass wedge shifts the spot toward its striped edge by the distance measured between the cross and reference spot.",
                    "Four matched key centers calibrate each planar affine camera chart. The second brass key checks local orientation and the fitted chart. Independent native pixel boxes and height correction allowance are retained.",
                    "The printed or machined ring centers are coaxial with the emitting port axes, and each visible brass crown is coaxial with its contact foot.",
                    "All geometric variables range freely over the reported rational bands with any positive common denominator.",
                ],
            }
        )
    )


def bundle(terms: list[str]) -> str:
    return "⟨" + ", ".join(terms) + "⟩"


def vec(terms: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(terms) + "].get i)"


def ports(values: dict[str, str]) -> str:
    return (
        "(fun | .nw => "
        + values["NW"]
        + " | .ne => "
        + values["NE"]
        + " | .sw => "
        + values["SW"]
        + " | .se => "
        + values["SE"]
        + ")"
    )


def phases(values: dict[str, str]) -> str:
    return "(fun | .amber => " + values["amber"] + " | .teal => " + values["teal"] + ")"


def pair(value: list[int]) -> str:
    return bundle([str(entry) for entry in value])


def bands(value: list[list[int]]) -> str:
    return bundle([pair(entry) for entry in value])


def lean_world(data: Record) -> str:
    return bundle(
        [
            "1",
            "." + data["port"].lower(),
            ports({p: pair(value) for p, value in data["centers"].items()}),
            phases(
                {
                    f: ports({p: pair(value) for p, value in row.items()})
                    for f, row in data["deviations"].items()
                }
            ),
            vec(
                [
                    bundle([pair(point) for point in data["triangles"][letter]])
                    for letter in OPTIONS
                ]
            ),
            vec(
                [
                    bundle(list(map(str, data["clearance"][letter])))
                    for letter in OPTIONS
                ]
            ),
        ]
    )


def lean_evidence(data: Record) -> str:
    optical = phases(
        {
            f: bundle(
                [
                    ports({p: bands(b) for p, b in row["input"].items()}),
                    ports({p: bands(b) for p, b in row["deviation"].items()}),
                    bands(row["observed"]),
                ]
            )
            for f, row in data["optics"].items()
        }
    )
    query = vec(
        [
            ports({p: bands(b) for p, b in data["cradles"][letter]["port"].items()})
            for letter in OPTIONS
        ]
    )
    feet = vec(
        [
            bundle([bands(b) for b in data["cradles"][letter]["feet"]])
            for letter in OPTIONS
        ]
    )
    clearance = vec(
        [
            bundle(
                [
                    pair(data["clearance"]["options"][letter][k])
                    for k in ("offset", "collar", "bore")
                ]
            )
            for letter in OPTIONS
        ]
    )
    return bundle([optical, query, feet, clearance])


def proposition(world: str, i: int, value: bool) -> str:
    claim = f"chosen {world} {i}"
    return claim if value else "¬ " + claim


def conjunction(claims: list[str]) -> str:
    return " ∧ ".join(f"({claim})" for claim in claims)


def emit_world(layout: Record, archived: dict[str, str], _source: Record) -> list[str]:
    lines = [
        "open PrismCradle",
        "set_option maxRecDepth 4096",
        "set_option maxHeartbeats 1000000",
    ]
    names = STATES | {
        state: state for state in layout["worlds"] if state not in STATES.values()
    }
    for name, state in names.items():
        data = world_metrics(layout, state)
        stem = f"{PREFIX}_{name}"
        obj = stem + "_world"
        lines.append(f"def {obj} : World := {lean_world(data)}")
        goals = []
        verdicts = []
        for i, letter in enumerate(OPTIONS):
            verdict = f"{stem}_world_{letter.lower()}"
            goal = proposition(obj, i, letter in data["answer"])
            lines.append(theorem(verdict, goal, "by decide"))
            goals.append(goal)
            verdicts.append(verdict)
        lines.append(theorem(f"{stem}_gt", conjunction(goals), bundle(verdicts)))
        if name in archived and data["answer"] != archived[name]:
            raise ValueError("A checked world label differs from its archived answer.")
    return lines


def emit_source(
    options: dict[str, str], _archive: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four lettered predicate labels changed.")
    lines = []
    for variant, readings in report["readings"].items():
        actual = f"{PREFIX}_{variant}_world"
        for key, data in readings.items():
            stem = f"{PREFIX}_{variant}" + ("_px2" if key == "within_2px" else "")
            ev = stem + "_rgb"
            compat = stem + "_compatible"
            unique = stem + "_onlyPort"
            port = "." + data["active"].lower()
            lines.extend(
                [
                    f"def {ev} : Evidence := {lean_evidence(data)}",
                    theorem(
                        compat,
                        f"FitAdmits {ev} {actual}",
                        "by\n  refine ⟨⟨by decide, by decide, by decide, ?_⟩, ?_⟩\n"
                        "  all_goals\n    intro i\n"
                        "    have h : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 := by omega\n"
                        "    rcases h with rfl | rfl | rfl | rfl <;> decide",
                    ),
                    theorem(
                        f"{stem}_exists",
                        f"∃ w, FitAdmits {ev} w",
                        bundle([actual, compat]),
                    ),
                    theorem(
                        unique,
                        f"∀ p, (allowed ({ev}.optics .amber) p && allowed ({ev}.optics .teal) p) = true → p = {port}",
                        "by\n  intro p\n  cases p <;> decide",
                    ),
                ]
            )
            names = []
            goals = []
            for i, letter in enumerate(OPTIONS):
                inside = data["option_verdicts"][letter]["inside"]
                clear = data["option_verdicts"][letter]["clear"]
                value = inside and clear
                name = option_name(stem, letter)
                guard = f"{stem}_{letter.lower()}_guard"
                clip_guard = f"{stem}_{letter.lower()}_clip"
                pred = "guardInside" if inside else "guardOutside"
                local = "proveChoice" if inside else "rejectChoice"
                lines.append(
                    theorem(
                        guard,
                        f"{pred} ({ev}.triangles {i}) ({ev}.cradleCenters {i} {port})",
                        "by decide",
                    )
                )
                lines.append(
                    theorem(
                        clip_guard,
                        f"({ev}.clearance {i}).{'safe' if clear else 'clips'}",
                        "by decide",
                    )
                )
                goal = proposition("world", i, value)
                support = f"{local} evidence.1 (commonPort evidence.1 {unique}) {guard}"
                if value:
                    proof = f"⟨{support}, clearChoice evidence {clip_guard}⟩"
                elif inside:
                    proof = f"fun h => clipChoice evidence {clip_guard} h.2"
                else:
                    proof = f"fun h => ({support}) h.1"
                lines.append(
                    theorem(
                        name,
                        f"∀ world, FitAdmits {ev} world → {goal}",
                        f"fun _world evidence => {proof}",
                    )
                )
                names.append(name)
                goals.append(goal)
            lines.append(
                theorem(
                    f"{stem}_source",
                    f"∀ world, FitAdmits {ev} world → " + conjunction(goals),
                    "fun world h => " + bundle([f"{name} world h" for name in names]),
                )
            )
    return lines


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    emit_world,
    validate_finite_scene,
    labels,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
