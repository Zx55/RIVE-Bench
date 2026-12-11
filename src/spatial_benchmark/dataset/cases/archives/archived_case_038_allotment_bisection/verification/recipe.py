"""Bind registered pixel evidence to the normalized bed-area partition proof."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    CAMERAS,
    CAPTURE_WORLDS,
    EDGE_X,
    INDEX_Y,
    LABELS,
    OPTIONS,
    PINS_Y,
    QUERY,
    area,
    clip,
    layout as physical_layout,
)
from .measure import measure

PREFIX = "allotment_bisection"
ROLES = {2: "near", 3: "plan", 4: "far"}
PIN_ROLES = ("near", "far")
ZERO = [0, 0]


def labels(world: Record) -> dict[str, str]:
    return {variant: LABELS[world["case_worlds"][variant]] for variant in VARIANTS}


def middle(span: list[int]) -> float:
    return sum(span) / 2


def overlaps(a: list[int], b: list[int]) -> bool:
    return a[0] < b[1] and b[0] < a[1]


def check_geometry(layout: Record, world: Record) -> list[str]:
    if world["authored_layout"] != layout or world["case_worlds"] != CAPTURE_WORLDS:
        raise ValueError("The actual allotment and annotated layout disagree.")
    for variant in VARIANTS:
        geometry = world["evaluated_geometry"][variant]
        case_world = layout["worlds"][CAPTURE_WORLDS[variant]]
        for side, x in enumerate(EDGE_X):
            for end, y in enumerate(INDEX_Y):
                index = geometry[f"Paving index center {side} {end}"]["bounds_um"]
                if any(
                    abs(middle(index[axis]) - 1_000_000 * goal) > 2
                    for axis, goal in enumerate((x, y))
                ):
                    raise ValueError(
                        "A common coordinate anchor moved between the views."
                    )
        for i, (x, y) in enumerate(
            zip(case_world["pins_mm"], layout["pins_y_mm"], strict=True)
        ):
            pin = geometry[f"Dark dimple at the bronze pin center {i}"]["bounds_um"]
            if any(
                abs(middle(pin[k]) - 1000 * value) > 2 for k, value in enumerate((x, y))
            ):
                raise ValueError(
                    "A brass pin center has moved off the measured line endpoint."
                )
        for letter, bed in case_world["beds"].items():
            material = geometry[f"Exposed soil inside {OPTIONS[letter]}"]
            poly = material["polygon_um"]
            if len(poly) != len(bed["polygon"]):
                raise ValueError("The observed bed outline is incomplete.")
            if any(
                max(abs(v[0] - 1000 * p[0]), abs(v[1] - 1000 * p[1])) > 2
                for v, p in zip(poly, bed["polygon"], strict=True)
            ):
                raise ValueError(
                    "The visible inside boundary and planar bed model differ."
                )
            height = [row[2] for row in poly]
            if max(height) - min(height) > 2:
                raise ValueError("A soil polygon does not lie in its plan plane.")
            for name, obj in geometry.items():
                if name.startswith("Clutter "):
                    if all(
                        overlaps(material["bounds_um"][i], obj["bounds_um"][i])
                        for i in (0, 1)
                    ):
                        raise ValueError(
                            "A decorative garden prop obscures part of a bed outline."
                        )
        ornament = [
            middle(b)
            for b in geometry["Onions bed circular decorative inset"]["bounds_um"][:2]
        ]
        if (
            max(abs(a - b) for a, b in zip(ornament, (-156000, -1200000), strict=True))
            > 2
        ):
            raise ValueError(
                "The centering motif no longer occupies its visible position."
            )

    for name, state in layout["worlds"].items():
        x0, x1 = state["pins_mm"]
        y0, y1 = layout["pins_y_mm"]

        def use(y):
            return ((y1 - y) * x0 + (y - y0) * x1) / (y1 - y0)

        pins, beds = physical_layout(name)
        for letter, node in state["beds"].items():

            def imbalance(rect):
                xlo, xhi, ylo, yhi = rect
                positions = [use(ylo), use(yhi)]
                if max(positions) <= xlo:
                    return -(yhi - ylo) * (xhi - xlo)
                if min(positions) <= xlo or max(positions) >= xhi:
                    raise ValueError(
                        "The line crosses a different edge before reaching the rectangle ends."
                    )
                return (yhi - ylo) * (sum(positions) - xlo - xhi)

            proposed = imbalance(node["outer"])
            if node["notch"]:
                proposed -= imbalance(node["notch"])
            bed = next(b for b in beds if b.label == OPTIONS[letter])
            polygon_value = (area(bed.points) - 2 * area(clip(bed.points, pins))) * 1e6
            if abs(proposed - polygon_value) > 0.001:
                raise ValueError(
                    "The certified affine cut differs from full polygon clipping."
                )
    _, span, _ = CAMERAS["plan"]
    if (
        max(abs(y) for y in INDEX_Y) >= span / 2
        or min(abs(y) for y in PINS_Y) - 0.065 <= span / 2
    ):
        raise ValueError(
            "The plan crop should contain the index tiles and exclude both pins."
        )
    return [
        "The two separately photographed brass centers and four stable paving inlays bind all views to the same plan.",
        "The evaluated inner soil polygons match the checked rectangles and single rectangular notch. No background props cover their outlines.",
        "For the base and every omission, the signed rectangle integrations coincide with direct clipping of each complete actual polygon.",
    ]


def plus(x: list[int], y: list[int]) -> list[int]:
    return [x[0] + y[0], x[1] + y[1]]


def minus(x: list[int], y: list[int]) -> list[int]:
    return [x[0] - y[1], x[1] - y[0]]


def times(x: list[int], y: list[int]) -> list[int]:
    values = [a * b for a in x for b in y]
    return [min(values), max(values)]


def rectangle_bounds(
    evidence: Record, rectangle: list[list[int]]
) -> tuple[list[int], list[int]]:
    xn, yn = evidence["near"]
    xf, yf = evidence["far"]
    dx = minus(yf, yn)
    x0, x1, y0, y1 = rectangle
    h = minus(y1, y0)
    full = times(h, minus(x1, x0))
    lines = [plus(times(minus(yf, y), xn), times(minus(y, yn), xf)) for y in (y0, y1)]
    left, right = times(dx, x0), times(dx, x1)
    if max(edge[1] for edge in lines) <= left[0]:
        return minus(ZERO, times(dx, full)), full
    if (
        min(edge[0] for edge in lines) <= left[1]
        or max(edge[1] for edge in lines) >= right[0]
    ):
        raise ValueError(
            "Pin and contour errors leave an unresolved line-clipping branch."
        )
    return times(h, minus(plus(*lines), times(dx, plus(x0, x1)))), full


def normalized(evidence: Record, answer: str) -> Record:
    certificate = {}
    dy = minus(evidence["far"][1], evidence["near"][1])
    for letter, bed in evidence["beds"].items():
        cut, full = rectangle_bounds(evidence, bed["outer"])
        if bed["has_notch"]:
            cutout, fullcut = rectangle_bounds(evidence, bed["notch"])
            cut, full = minus(cut, cutout), minus(full, fullcut)
        num = [max(0, cut[0], -cut[1]), max(-cut[0], cut[1])]
        if full[0] <= 0 or dy[0] <= 0:
            raise ValueError(
                "An observed polygon or pin distance has zero area or length."
            )
        percent = [100 * num[0] / (full[1] * dy[1]), 100 * num[1] / (full[0] * dy[0])]
        certificate[letter] = {
            "imbalance_numerator": num,
            "area_mm2": full,
            "normalized_imbalance_pct": [round(v, 4) for v in percent],
        }
    smallest = certificate[answer]["normalized_imbalance_pct"][1]
    margin = {
        letter: round(data["normalized_imbalance_pct"][0] - smallest, 4)
        for letter, data in certificate.items()
        if letter != answer
    }
    if min(margin.values()) <= 0:
        raise ValueError(
            "The normalized area mismatch remains unresolved under source error."
        )
    return {"beds": certificate, "separation_percentage_points": margin}


def source(root: Path, layout: Record, world: Record) -> Record:
    marks = read_json(root / "private/observations.json")
    images = original_images(root)
    binding = {
        (row["variant"], row["view"]): row["sha256"] for row in world["captures"]
    }
    result = {}
    for variant in VARIANTS:
        m = marks[variant]
        state = layout["worlds"][CAPTURE_WORLDS[variant]]
        if [r["view"] for r in images[variant]] != list(ROLES):
            raise ValueError(
                "Two brass thresholds and the complete bed plan are required."
            )
        for row in images[variant]:
            index, digest = row["view"], row["sha256"]
            if (
                digest != m["image_sha256"][str(index)]
                or digest != binding[variant, index]
            ):
                raise ValueError("A plan observation refers to a different capture.")
        if m["plan"]["names"] != OPTIONS:
            raise ValueError("The photographed bed names do not identify the options.")
        bands = measure(m)
        for i, role in enumerate(PIN_ROLES):
            if any(
                not q[0] <= v <= q[1]
                for q, v in zip(
                    bands[role],
                    (state["pins_mm"][i], layout["pins_y_mm"][i]),
                    strict=True,
                )
            ):
                raise ValueError("An actual brass pin is outside its source interval.")
        for letter, actual in state["beds"].items():
            measured = bands["beds"][letter]
            if measured["has_notch"] != bool(actual["notch"]):
                raise ValueError("The image measures a different physical outline.")
            for key in ("outer", "notch"):
                if any(
                    not a[0] <= v <= a[1]
                    for a, v in zip(measured[key], actual[key] or [0] * 4, strict=True)
                ):
                    raise ValueError(
                        "A real soil edge is outside the bounds of the observed outline."
                    )
        result[variant] = {
            "marks": m,
            "bands": bands,
            "scores": normalized(bands, state["answer"]),
        }
    return result | {
        "model": "Four white centers on two stable courses register the nadir bed photograph. The two brass thresholds share an opposing pair each. Independent ±1.10 pixel marks give outward integer bands on both pin coordinates and all actual soil boundaries. The cut is affine in plan. Its signed area imbalance through a whole rectangle is its height times the sum of the cut displacements at the ends. The L bed subtracts its rectangular notch using the verified clipping branch. The absolute difference is divided by the full bed area before comparing all options."
    }


def row(items: list) -> str:
    return "⟨" + ", ".join(str(i) for i in items) + "⟩"


def by_bed(entries: list[str]) -> str:
    return "fun k => " + " ".join(
        [
            *(f"if k = {i} then {e} else" for i, e in enumerate(entries[:-1])),
            entries[-1],
        ]
    )


def world_term(state: Record, pin_y: list[int]) -> str:
    pins = [row([x, y]) for x, y in zip(state["pins_mm"], pin_y, strict=True)]
    plots = [
        row(
            [row(b["outer"]), row(b["notch"] or [0] * 4), str(bool(b["notch"])).lower()]
        )
        for b in state["beds"].values()
    ]
    return row([*pins, by_bed(plots)])


def evidence_term(bands: Record) -> str:
    ends = [row([row(a) for a in bands[role]]) for role in PIN_ROLES]
    plots = [
        row(
            [
                row([row(a) for a in v["outer"]]),
                row([row(a) for a in v["notch"]]),
                str(v["has_notch"]).lower(),
            ]
        )
        for v in bands["beds"].values()
    ]
    return row([*ends, by_bed(plots)])


def verdict(w: str, winner: str) -> str:
    i = tuple(OPTIONS).index(winner)
    return " ∧ ".join(f"moreEven {w} {i} {j}" for j in range(4) if j != i)


def proof_text(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    output = ["open AllotmentBisection"]
    for variant in VARIANTS:
        p = f"{PREFIX}_{variant}"
        w, o = f"{p}_world", f"{p}_evidence"
        answer = answers[variant]
        a = tuple(OPTIONS).index(answer)
        output.append(
            f"def {w} : World := {world_term(layout['worlds'][CAPTURE_WORLDS[variant]], layout['pins_y_mm'])}"
        )
        output.append(
            f"def {o} : Observation := {evidence_term(evidence[variant]['bands'])}"
        )
        output.append(
            f"theorem {p}_gt : {verdict(w, answer)} := by decide\n#print axioms {p}_gt"
        )
        output.append(
            f"theorem {p}_observes : Admits {o} {w} := by\n"
            "  unfold Admits PointSeen BedsSeen RectSeen SpatialProofs.Interval.Contains\n"
            f"  decide\n#print axioms {p}_observes"
        )
        proved = []
        for j, letter in enumerate(OPTIONS):
            if letter == answer:
                continue
            name = option_name(p, letter)
            output.append(
                f"theorem {name} (w : World) (seen : Admits {o} w) : moreEven w {a} {j} := by\n"
                f"  exact preferFromBounds seen (by decide) (by decide) (by decide)\n#print axioms {name}"
            )
            proved.append(f"{name} w seen")
        winner = option_name(p, answer)
        output.append(
            f"theorem {winner} (w : World) (seen : Admits {o} w) : {verdict('w', answer)} := {row(proved)}\n#print axioms {winner}"
        )
        output.append(
            f"theorem {p}_source (w : World) (seen : Admits {o} w) : {verdict('w', answer)} := {winner} w seen\n#print axioms {p}_source"
        )
    o = f"{PREFIX}_base_evidence"
    for missing in ("near", "far", "plan"):
        stage = f"without_{missing}"
        w = f"{PREFIX}_{stage}"
        output.append(
            f"def {w} : World := {world_term(layout['worlds'][stage], layout['pins_y_mm'])}"
        )
        terms = {
            "near": f"PointSeen {o}.near {w}.near",
            "far": f"PointSeen {o}.far {w}.far",
            "plan": f"BedsSeen {o} {w}",
        }
        retained = " ∧ ".join(v for k, v in terms.items() if k != missing)
        name = f"{PREFIX}_omission_{missing}"
        output.append(
            f"theorem {name} : {retained} ∧ {verdict(w, LABELS[stage])} := by\n"
            "  simp only [PointSeen, BedsSeen, RectSeen, SpatialProofs.Interval.Contains]\n"
            f"  decide\n#print axioms {name}"
        )
    w = f"{PREFIX}_base_world"
    name = f"{PREFIX}_onions_center_alias"
    output.append(
        f"theorem {name} : line {w} (-1200) = D {w} * (-156) ∧ "
        f"({w}.bed 1).outside.xmin + ({w}.bed 1).outside.xmax = 2 * (-156) ∧ moreEven {w} 2 1 := by decide\n"
        f"#print axioms {name}"
    )
    return output


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proof_text,
    check_geometry=check_geometry,
    labels=labels,
    lean_sources=Path(__file__).parents[1] / "lean",
)
