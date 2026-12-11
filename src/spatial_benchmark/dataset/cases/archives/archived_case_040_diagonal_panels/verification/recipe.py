"""Transform the two signed spans into a stable full diagonal silhouette width."""

from itertools import pairwise
from math import sqrt
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import OPTIONS, PRIVATE, QUERY, STATES, geometry, role_for
from .rgb import source

PREFIX = "wideapparent"
LETTERS = "ABCD"


def pack(terms: list[str]) -> str:
    return "⟨" + ", ".join(terms) + "⟩"


def key(letter: str) -> str:
    return "." + letter.lower()


def stem(name: str) -> str:
    return PREFIX + "_" + name.replace("-", "_")


def axis(row: Record) -> str:
    return "true" if row["view_diagonal"] == 1 else "false"


def table(name: str, row: Record) -> str:
    values = []
    for letter in LETTERS:
        measured = pack(list(map(str, row["panel"][letter]["span_mm"])))
        values.append(f"  | {key(letter)} => {measured}")
    return f"def {name} : Mark → Span\n" + "\n".join(values)


def feature(ray: Record, tag: str) -> bool:
    return ray["in_frame"] and (ray["object"] or "").startswith(tag)


def separate_silhouettes(data: Record, diameter: int) -> None:
    sig = data["view_diagonal"]
    padding = sqrt(2) * diameter / 2
    edges = []
    for item in data["panel"].values():
        offsets = [x - sig * y for x, y in item["ends_mm"]]
        edges.append((min(offsets) - padding, max(offsets) + padding))
    if any(last[1] + 90 >= upcoming[0] for last, upcoming in pairwise(sorted(edges))):
        raise ValueError(
            "Panels overlap or are too close to separate in an approach silhouette."
        )


def separate_supports(data: Record, layout: Record) -> None:
    sign = data["view_diagonal"]
    r = sqrt(2) * (layout["diameter_mm"] + layout["diameter_tolerance_mm"]) / 2
    post_reach = 2 * layout["post_half_width_mm"]
    for shape in data["panel"].values():
        ends = shape["ends_mm"]
        spans = [x - sign * y for x, y in ends]
        far = min(sign * x + y for x, y in ends) - r
        for x, y in layout["support_post_mm"]:
            if sign * x + y + post_reach < far:
                continue
            near_horizontal = x - sign * y
            if (
                min(spans) - r < near_horizontal + post_reach
                and near_horizontal - post_reach < max(spans) + r
            ):
                raise ValueError(
                    "An upright obstructs a colored panel at viewing height."
                )


def check_geometry(layout: Record, native: Record) -> list[str]:
    if (
        layout != geometry()
        or native["authored_layout"] != layout
        or native["stage"] != "dressed"
    ):
        raise ValueError(
            "The authored panels or viewpoint differ from the projected case."
        )
    for data in (layout["states"] | layout["controls"]).values():
        separate_silhouettes(
            data, layout["diameter_mm"] + layout["diameter_tolerance_mm"]
        )
        separate_supports(data, layout)
    captures = {(row["variant"], row["view"]): row for row in native["captures"]}
    required = {(variant, j) for variant in STATES for j in (1, 2, 3, 4)} | {
        ("base", view) for view in PRIVATE
    }
    if set(captures) != required or len(captures) != len(native["captures"]):
        raise ValueError("An elevation, approach, or held-view control is missing.")
    for (variant, view), photo in captures.items():
        role, mode = role_for(variant, view)
        expected_type = "ORTHO" if role < 4 else "PERSP"
        if (photo["role"], photo["state"], photo["device"], photo["camera_type"]) != (
            role,
            mode,
            "CPU",
            expected_type,
        ):
            raise ValueError("A camera original uses a different projection or stage.")
        if role < 4 and any(
            not feature(mark, "Four separate paving datum blocks")
            for mark in photo["anchors"]
        ):
            raise ValueError("The signed-axis markers cannot be matched.")
        if role in (1, 2):
            if any(
                not feature(band, "Opaque canopy with banded southwest post")
                for band in photo["scale_bands"]
            ):
                raise ValueError("A band of the common scale post is occluded.")
            for letter, panel in photo["panels"].items():
                for name in ("brass", "pale", "face"):
                    if not feature(panel[name], f"Colored panel {letter} "):
                        raise ValueError(
                            "A signed endpoint or panel color is not visible."
                        )
        if role == 3:
            for label, probe in photo["approach_coverage"].items():
                if len(probe) != 19 or any(
                    not hit.startswith(f"Colored panel {label} ") for hit in probe
                ):
                    raise ValueError(
                        "A marked approach ray is blocked before reaching its panel."
                    )
            if any(
                not feature(p, "Opaque canopy with banded southwest post")
                for p in photo["hidden_panels"]
            ):
                raise ValueError(
                    "The overhead sees a hidden panel instead of the canopy."
                )
            if any(
                not feature(photo["marker"][p], "On-site viewing stripe")
                for p in ("ring", "stripe")
            ):
                raise ValueError("The marked direction is not visible in the overhead.")
    return [
        "The registered brass and pale end caps fix the signed two-axis components. Both elevation sources display the same banded two-meter scale on the southwest post.",
        "The opaque canopy covers all four spans in the plan. The painted stripe is an exact diagonal of the shared square paving.",
        "Each thin sheet is enclosed by the convex hull of its two round stiles. On either 45 degree diagonal their full apparent width includes the stile diameter. None of the four panel silhouettes overlap. The eye-height interval check excludes the full support footprints, and 19 horizontal rays per panel pass through the plaza clutter without obstruction.",
        "The certified comparisons allow 20 mm in either signed component and 8 mm in the nominal 148 mm stile diameter.",
    ]


def labels(native: Record) -> dict[str, str]:
    return {
        key: row["answer"] for key, row in native["authored_layout"]["states"].items()
    }


def world_proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    proof = ["open DiagonalPanels"]
    for mode, row in (layout["states"] | layout["controls"]).items():
        name = stem(mode)
        vector = name + "_spans"
        world = name + "_world"
        proof.append(table(vector, row))
        proof.append(
            f"def {world} : World := ⟨{axis(row)}, {vector}, fun _ => 148, 1414214, 1000000⟩"
        )
        if mode in answers and answers[mode] != row["answer"]:
            raise ValueError(
                "The frozen answer differs from the compared finite widths."
            )
        props = [
            f"(widest {world} {key(letter)})"
            if letter == row["answer"]
            else f"(¬ widest {world} {key(letter)})"
            for letter in LETTERS
        ]
        proof.append(theorem(name + "_gt", " ∧ ".join(props)))
    base = stem("base") + "_world"
    for mode, index, dim, new in (
        ("other-x", 1, "y", "D"),
        ("other-y", 2, "x", "C"),
        ("twin", 3, "", "A"),
    ):
        w = stem(mode) + "_world"
        if dim:
            held = f"(∀ q, ({base}.panels q).{dim} = ({w}.panels q).{dim}) ∧ {base}.northeast = {w}.northeast"
            support = ["fun q => by cases q <;> rfl", "rfl"]
        else:
            held = f"({base}.panels = {w}.panels)"
            support = ["rfl"]
        proof.append(
            theorem(
                f"{PREFIX}_omit{index}",
                f"{held} ∧ widest {base} .b ∧ widest {w} {key(new)}",
                pack(support + ["by decide", "by decide"]),
            )
        )
    spans = stem("base") + "_spans"
    a = f"({spans} .a)"
    largest = f"({a}.x * {a}.x + {a}.y * {a}.y)"
    others = [f"({spans} {key(letter)})" for letter in "BCD"]
    proof.append(
        theorem(
            f"{PREFIX}_long_red",
            " ∧ ".join(
                f"({largest} > {other}.x * {other}.x + {other}.y * {other}.y)"
                for other in others
            ),
        )
    )
    return proof


def source_proofs(
    options: dict[str, str], labels: dict[str, str], read: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The packet's panel colors differ from their measured bodies.")
    proof = []
    for variant, row in read["variants"].items():
        name = stem(variant)
        read_table = name + "_measured"
        w = name + "_world"
        evidence = name + "_evidence"
        proof.append(table(read_table, row))
        proof.append(f"def {evidence} : Evidence := ⟨{axis(row)}, {read_table}⟩")
        proof.append(
            theorem(
                name + "_compatible",
                f"Admits {evidence} {w}",
                "by\n  refine ⟨rfl, ?_, ?_⟩\n  · unfold scaleOK; decide\n"
                "  · intro m; cases m <;> unfold agreeSpan near diameterOK <;> decide",
            )
        )
        proof.append(
            theorem(
                name + "_inhabited",
                f"∃ w, Admits {evidence} w",
                pack([w, name + "_compatible"]),
            )
        )
        winner = key(labels[variant])
        claims, uses = [], []
        for choice in LETTERS:
            label = key(choice)
            named = option_name(name, choice)
            yes = choice == labels[variant]
            fact = f"widest w {label}"
            prop = f"({fact})" if yes else f"(¬ {fact})"
            method = (
                f"keptWinner {evidence} w {winner} h (by decide)"
                if yes
                else f"rejected {evidence} w {winner} {label} h (by decide) (by decide)"
            )
            proof.append(
                theorem(
                    named, f"∀ w, Admits {evidence} w → {prop}", f"fun w h => {method}"
                )
            )
            claims.append(prop)
            uses.append(f"{named} w h")
        proof.append(
            theorem(
                name + "_source",
                f"∀ w, Admits {evidence} w → " + " ∧ ".join(claims),
                "fun w h => " + pack(uses),
            )
        )
    return proof


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
