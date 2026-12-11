"""Certify downward contact paths in the photographed market fixture."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import OPTIONS, PRIVATE, QUERY, STATES, geometry, role_for
from .rgb import source

PREFIX = "marketchain"
LETTERS = "ABCD"


def pack(parts: list[str]) -> str:
    return "⟨" + ", ".join(parts) + "⟩"


def key(letter: str) -> str:
    return "." + letter.lower()


def boolean(value: bool) -> str:
    return "true" if value else "false"


def function(name: str, type_name: str, values: list[str]) -> str:
    return f"def {name} : Mark → {type_name}\n" + "\n".join(
        f"  | {key(letter)} => {value}"
        for letter, value in zip(LETTERS, values, strict=True)
    )


def mapping(label_list: list[str]) -> list[str]:
    return [key(LETTERS[label_list.index(letter)]) for letter in LETTERS]


def labels(world: Record) -> dict[str, str]:
    return {
        name: row["answer"] for name, row in world["authored_layout"]["states"].items()
    }


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or layout != world["authored_layout"]
        or world["stage"] != "dressed"
    ):
        raise ValueError(
            "The checked market fixture layout differs from the photographed one."
        )
    observed = {(r["variant"], r["view"]): r for r in world["captures"]}
    required = {(v, k) for v in STATES for k in range(1, 5)} | {
        ("base", k) for k in PRIVATE
    }
    if set(observed) != required or len(observed) != len(world["captures"]):
        raise ValueError("The native tray-set or side camera receipts are incomplete.")
    for (variant, identifier), photo in observed.items():
        role, state = role_for(variant, identifier)
        projection = "ORTHO" if role == 2 else "PERSP"
        if (photo["role"], photo["state"], photo["device"], photo["camera_type"]) != (
            role,
            state,
            "CPU",
            projection,
        ):
            raise ValueError(
                "A native market original is labeled with the wrong state."
            )
        config = (
            layout["states"][variant]
            if identifier not in PRIVATE
            else layout["controls"][state]
        )
        if role == 1:
            for tray, ray in zip(config["trays"], photo["trays"], strict=True):
                if not ray["in_frame"] or not (ray["object"] or "").startswith(
                    f"Tray {tray}"
                ):
                    raise ValueError(
                        "The tray binds to a different runner in the render."
                    )
        if role == 2:
            for patch, ray in zip(config["pad_rows"], photo["gap_rays"], strict=True):
                filled = patch["top_mm"] == config["runner_bottom_mm"]
                expected = "Rear pads" if filled else "Fixed market frame"
                if not ray["in_frame"] or not (ray["object"] or "").startswith(
                    expected
                ):
                    raise ValueError(
                        "The intended gap witness is hidden or is a different contact."
                    )
        if role == 3:
            for gap, foot in zip(config["foot_gap_mm"], photo["feet"], strict=True):
                red_pixels = foot["paving"][1] - foot["lower"][1]
                if (gap == 0 and red_pixels > 1) or (gap > 0 and red_pixels < 31):
                    raise ValueError(
                        "A footing gap is below the native projection margin."
                    )
    return [
        "The front runners touch the bases of their trays and have their own matching end fittings in both frames.",
        "A rear direct ray reaches either the flush pad's face or the red trestle behind the clear strip. The side close view remains supplementary.",
        "The two photographed feet have distinct paving incidence. The lower pale foot is clear of the paving and its lateral hanger is not a downward edge.",
        "After the red trestle is removed and other parts are held in position, each possible surviving path goes through its own rear pad, ledger, and upright.",
    ]


def world_proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    proof = ["open MarketChain"]
    for name, row in (layout["states"] | layout["controls"]).items():
        stem = f"{PREFIX}_{name.replace('-', '_')}"
        owner, pad_top = stem + "_owner", stem + "_pad_top"
        world = stem + "_world"
        proof.append(function(owner, "Mark", mapping(row["trays"])))
        proof.append(
            function(pad_top, "Int", [str(p["top_mm"]) for p in row["pad_rows"]])
        )
        dark, pale = row["foot_gap_mm"]
        proof.append(
            f"def {world} : MarketChain.World := ⟨{owner}, {pad_top}, "
            f"fun f => match f with | .dark => {dark} | .pale => {pale}⟩"
        )
        if name in answers and answers[name] != row["answer"]:
            raise ValueError("Exact support paths differ from the archived statement.")
        methods, claims = [], []
        for label in LETTERS:
            supported = f"afterRemoval {world} {key(label)}"
            claim = f"({supported})" if label in row["answer"] else f"(¬ ({supported}))"
            name = f"{stem}_world_option_{label.lower()}"
            proof.append(theorem(name, claim))
            claims.append(claim)
            methods.append(name)
        proof.append(theorem(f"{stem}_gt", " ∧ ".join(claims), pack(methods)))
    return proof


def source_proofs(
    options: dict[str, str], answers: dict[str, str], read: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The visible tray colors and their path options differ.")
    proof = []
    for variant, data in read["variants"].items():
        stem = f"{PREFIX}_{variant}"
        witness = stem + "_evidence"
        pad_state = stem + "_observed_contact"
        proof.append(function(pad_state, "Bool", list(map(boolean, data["contacts"]))))
        dark, pale = map(boolean, data["feet"])
        proof.append(
            f"def {witness} : Evidence := ⟨{stem}_owner, {pad_state}, "
            f"fun f => match f with | .dark => {dark} | .pale => {pale}⟩"
        )
        proof.append(
            theorem(
                f"{stem}_compatible",
                f"Admits {witness} {stem}_world",
                "by\n  refine ⟨rfl, ?_, ?_⟩\n"
                "  · intro rail; cases rail <;> unfold padTouches <;> decide\n"
                "  · intro ledger; cases ledger <;> unfold onPaving <;> decide",
            )
        )
        proof.append(
            theorem(
                f"{stem}_inhabited",
                f"∃ w, Admits {witness} w",
                f"⟨{stem}_world, {stem}_compatible⟩",
            )
        )
        uses, claims = [], []
        for label in LETTERS:
            condition = f"afterRemoval w {key(label)}"
            name = option_name(stem, label)
            actual = label in answers[variant]
            claim = f"({condition})" if actual else f"(¬ ({condition}))"
            via = f"observedPath {witness} w {key(label)} h"
            body = (
                f"fun w h => ({via}).mpr (by decide)"
                if actual
                else f"fun w h p => (show ¬ supported {witness} {key(label)} from by decide) (({via}).mp p)"
            )
            proof.append(theorem(name, f"∀ w, Admits {witness} w → {claim}", body))
            uses.append(f"{name} w h")
            claims.append(claim)
        proof.append(
            theorem(
                f"{stem}_source",
                f"∀ w, Admits {witness} w → " + " ∧ ".join(claims),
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
    multiple_select=True,
)
