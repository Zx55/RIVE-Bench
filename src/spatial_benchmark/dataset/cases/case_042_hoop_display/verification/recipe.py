"""Freeze hoop photographs into conditional Lean option and separation proofs."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_042_hoop_display.geometry import (
    brass_segments,
    upright_segments,
)
from spatial_benchmark.dataset.cases.case_042_hoop_display.layout import (
    CORE,
    OPTIONS,
    QUERY,
    UNIT_M,
    ZERO,
    geometry,
    state_for,
)
from .metrics import source_verdicts, world_record
from .rgb import read_packet

PREFIX = "hoop_display"
STATES = {"base": "base", "twin": "omit_4"}


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if (
        layout != geometry()
        or rendered["authored_layout"] != layout
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("Fixture and production geometry differ.")
    for capture in rendered["captures"]:
        role, state = state_for(capture["variant"], capture["view"])
        row = capture["findings"]
        node = layout["worlds"][state]
        if (
            row["role"] != role
            or row["state"] != state
            or row["camera_type"] != "ORTHO"
            or not row["same_physical_scene"]
        ):
            raise ValueError("A capture does not fit the shared registered world.")
        if role == 4 and abs(row.get("sensor_region_x", [0])[0] - 0.14) > 0.000001:
            raise ValueError("The knot macro must record its reviewed sensor crop.")
        for key, outline in (("brass", brass_segments), ("hoops", upright_segments)):
            for ring, params in node[key].items():
                data = row["shape_witnesses"][ring]
                corners = [
                    [p[0] * UNIT_M, p[1] * UNIT_M, ZERO + p[2] * UNIT_M]
                    for p, _ in outline(params)
                ]
                if (
                    data["outline"] != corners
                    or not data["closed"]
                    or abs(data["radius"] - 0.00175) > 1e-8
                ):
                    raise ValueError(
                        "A renderer loop does not realize its closed surveyed plane."
                    )
        if (
            not row["ribbon"]["closed_collar"]
            or row["ribbon"]["carrier"] != node["tagged"]
            or not all(
                row["guards"][k] for k in ("fore_clamp", "plan_visor", "bearing_foot")
            )
        ):
            raise ValueError("The actual cloth or opaque observation guards changed.")
        if {k: v["label"] for k, v in row["labels"].items()} != {
            k: v["tag"] for k, v in node["hoops"].items()
        }:
            raise ValueError(
                "Physical tag attachments do not match the reviewed loop identities."
            )
    return [
        "The renderer realizes six closed near-rectangular centerlines in horizontal and perpendicular vertical planes, with 1.75 mm wire radius and 4 mm in-plane corner bends.",
        "Under 2 mm per centerline covers the guarded corner deviation. Every world and source band separates the unrounded rods by more than 7.5 mm.",
        "Both continuous level brass rails remain visible through finite pass-through guards. The knot wraps its recorded rail and the support foot establishes orientation.",
        "Graphite clips have separate flat plaques attached to their rail, with identical non-letter silhouettes. Booth trim, locator and knot visor are fixed physical objects.",
    ]


def archived_labels(world: Record) -> dict[str, str]:
    worlds = world["authored_layout"]["worlds"]
    return {v: world_record(worlds[k])["answer"] for v, k in STATES.items()}


def source(root: Path, layout: Record, _world: Record) -> Record:
    readings = {}
    for variant, images in original_images(root).items():
        if [value["view"] for value in images] != list(CORE):
            raise ValueError(
                "Require the four camera roles in independent sufficient order."
            )
        paths = {row["view"]: image_path(root, row["path"]) for row in images}
        data = {}
        for px in (2, 3):
            observed = read_packet(paths, px)
            result = source_verdicts(observed)
            actual = world_record(layout["worlds"][STATES[variant]])
            if result["answer"] != actual["answer"]:
                raise ValueError("Source and authored world option verdicts differ.")
            data[f"within_{px}px"] = observed | result
        readings[variant] = data
    return {
        "readings": readings,
        "assumptions": [
            "Public flat rectangular loop premise. Wide/shallow cross sections use the straight portions outside 4 mm rounded corners.",
            "Three RGB-visible fiducials establish each frame and front-width evidence maps its wider and narrower outlines to photographed heights.",
            "C/D engraving is bound to the physical clips within the slit. Ribbon color binds to gold through an independently reviewed continuous knot, with a visible oak stand foot.",
        ],
    }


def truth(flag: bool) -> str:
    return "true" if flag else "false"


def vals(values: list[str]) -> str:
    return "⟨" + ", ".join(values) + "⟩"


def array(values: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(values) + "].get i)"


def span(v: list[int]) -> str:
    return vals(list(map(str, v)))


def bands(v: list[list[int]]) -> str:
    return vals(list(map(span, v)))


def exact_brass(raw: Record) -> str:
    return vals([span(raw["x"]), span(raw["y"]), str(raw["z"])])


def exact_upright(raw: Record) -> str:
    return vals(
        [truth(raw["along_x"]), str(raw["offset"]), span(raw["extent"]), span(raw["z"])]
    )


def world_value(raw: Record) -> str:
    return vals(
        [
            "1",
            *(exact_brass(raw["brass"][k]) for k in ("lower", "upper")),
            truth(raw["upper"]),
            array([exact_upright(raw["rings"][k]) for k in OPTIONS]),
        ]
    )


def measured_brass(raw: Record) -> str:
    return vals([bands(raw["x"]), bands(raw["y"]), span(raw["z"])])


def measured_upright(raw: Record) -> str:
    return vals(
        [
            truth(raw["along_x"]),
            span(raw["offset"]),
            bands(raw["extent"]),
            bands(raw["z"]),
        ]
    )


def evidence_value(raw: Record) -> str:
    return vals(
        [
            *(measured_brass(raw["brass"][k]) for k in ("lower", "upper")),
            truth(raw["ribbon"]["selected"] == "upper"),
            array([measured_upright(raw["rings"][k]) for k in OPTIONS]),
        ]
    )


def target(world: str, index: int, yes: bool) -> str:
    value = f"answer {world} {index}"
    return value if yes else "¬ " + value


def conjunction(goals: list[str]) -> str:
    return " ∧ ".join(f"({g})" for g in goals)


def emit_world(layout: Record, archived: dict[str, str], _report: Record) -> list[str]:
    lines = [
        "open HoopDisplay",
        "set_option maxHeartbeats 0",
        "set_option maxRecDepth 4096",
    ]
    states = STATES | {k: k for k in layout["worlds"] if k != "base"}
    for variant, key in states.items():
        stem = f"{PREFIX}_{variant}"
        world_name = f"{stem}_world"
        raw = world_record(layout["worlds"][key])
        lines.extend(
            [
                f"def {world_name} : World := {world_value(raw)}",
                theorem(
                    f"{stem}_separated",
                    f"separatedWorld {world_name} = true",
                    "by decide",
                ),
            ]
        )
        names = []
        goals = []
        for i, k in enumerate(OPTIONS):
            name = f"{stem}_world_{k.lower()}"
            goal = target(world_name, i, k in raw["answer"])
            lines.append(theorem(name, goal, "by decide"))
            goals.append(goal)
            names.append(name)
        lines.append(theorem(f"{stem}_gt", conjunction(goals), vals(names)))
        if variant in archived and raw["answer"] != archived[variant]:
            raise ValueError(
                "The exact verdict agrees with neither archived choice set."
            )
    return lines


def emit_source(
    options: dict[str, str], _archive: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The four option labels changed independently of the proof contract."
        )
    statements = []
    for variant, readings in report["readings"].items():
        world = f"{PREFIX}_{variant}_world"
        for px in (2, 3):
            rec = readings[f"within_{px}px"]
            stem = f"{PREFIX}_{variant}" + ("_px2" if px == 2 else "")
            data = f"{stem}_rgb"
            statements += [
                f"def {data} : Evidence := {evidence_value(rec)}",
                theorem(
                    f"{stem}_separated_source",
                    f"separatedEvidence {data} = true",
                    "by decide",
                ),
                theorem(
                    f"{stem}_compatible",
                    f"Admits {data} {world}",
                    "⟨by decide, by decide, by decide, by decide, by decide⟩",
                ),
                theorem(
                    f"{stem}_exists",
                    f"∃ w, Admits {data} w",
                    f"⟨{world}, {stem}_compatible⟩",
                ),
            ]
            options = []
            goals = []
            for i, (key, result) in enumerate(rec["option_checks"].items()):
                name = option_name(stem, key)
                signs = vals(list(map(truth, result["signs"])))
                guard = f"{stem}_{key.lower()}_bounds"
                goal = target("other", i, result["linked"])
                statements.append(
                    theorem(
                        guard,
                        f"Bounds (chart {data}) ({data}.rings {i}) {signs}",
                        "by decide",
                    )
                )
                proof = f"by\n  intro other observed\n  have equality := matchesAnswer {data} other {i} {signs} observed {guard}\n  unfold answer\n  rw [equality]\n  decide"
                statements.append(
                    theorem(name, f"∀ other, Admits {data} other → {goal}", proof)
                )
                options.append(name)
                goals.append(goal)
            members = vals([f"{k} other observed" for k in options])
            statements.append(
                theorem(
                    f"{stem}_source",
                    f"∀ other, Admits {data} other → " + conjunction(goals),
                    f"fun other observed => {members}",
                )
            )
    return statements


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    emit_world,
    check_geometry,
    archived_labels,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
