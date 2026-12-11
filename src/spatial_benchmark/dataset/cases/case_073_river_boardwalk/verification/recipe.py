"""Verify the coupled ramp bearing, grade and end-to-end water sightline."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import OPTIONS, PRIVATE, QUERY, STATES, geometry, role_for
from .rgb import NAMES, evidence

PREFIX = "boardwalk"
LETTERS = "ABCD"


def key(index: int) -> str:
    return "." + LETTERS[index].lower()


def letter_key(letter: str) -> str:
    return "." + letter.lower()


def pack(fields: list[str]) -> str:
    return "⟨" + ", ".join(fields) + "⟩"


def point(number: list[int]) -> str:
    return pack([str(x) for x in number])


def branches(name: str, result_type: str, values: list[str]) -> str:
    return f"def {name} : Key → {result_type}\n" + "\n".join(
        f"  | {key(i)} => {value}" for i, value in enumerate(values)
    )


def condition(claim: str, passes: bool) -> str:
    return f"({claim})" if passes else f"(¬ ({claim}))"


def labels(world: Record) -> dict[str, str]:
    return {
        variant: row["answer"]
        for variant, row in world["authored_layout"]["states"].items()
    }


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError("The checked boardwalk is not the dressed native world.")
    found = {(c["variant"], c["view"]): c for c in world["captures"]}
    needed = {(t, v) for t in STATES for v in range(1, 5)} | {
        ("base", v) for v in PRIVATE
    }
    if set(found) != needed or len(found) != len(world["captures"]):
        raise ValueError("A fixed camera or counterworld capture is missing.")
    for (variant, view_id), row in found.items():
        role, state = role_for(variant, view_id)
        native_type = "ORTHO" if role in (1, 2) else "PERSP"
        if (row["role"], row["state"], row["device"], row["camera_type"]) != (
            role,
            state,
            "CPU",
            native_type,
        ):
            raise ValueError("A capture's native state or projection changed.")
        if role == 3 and any(
            test["in_frame"] and test["object"] != "Boardwalk shelter and landings"
            for test in row["covered_ramp"]
        ):
            raise ValueError("The overview no longer hides the ramp continuation.")
        if role == 6:
            table = (
                layout["states"]["base"]
                if state == "primary"
                else layout["controls"][state]
            )
            clear = table["answer"]
            for letter, rays in row["oracle"].items():
                clear_rays = all(
                    ray["object"] is None or ray["object"].startswith(f"Canoe {letter}")
                    for ray in rays
                )
                if (letter == clear) != clear_rays:
                    raise ValueError(
                        "An eye ray conflicts with the bow/stern option proof."
                    )
    return [
        "The shore photographs are orthographic, with a longitudinal level profile and a separate overhead horizontal chart.",
        "The evaluated opaque shelter occludes the underlying run from the waterfront. The shared zinc seam appears in the overhead ramp and waterfront frames.",
        "The checked eye rays run from the ring center to the two native hull tips. The eye is above the lower screen on the clear routes.",
        "The scene changes are an answer-changing mirrored bearing, a low-grade approach, and a moved pair of moored boats. The four released photographs all belong to the base world.",
    ]


def world_proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    stations = []
    for row in layout["stations"]:
        stations.append(
            pack(
                [
                    point(row["landing_mm"]),
                    point(row["eye_mm"]),
                    str(row["screen_y_mm"]),
                    *map(str, row["gap_mm"]),
                    str(row["deck_z_mm"]),
                    str(row["top_z_mm"]),
                ]
            )
        )
    proofs = [
        "open RiverBoardwalk",
        branches("riverStations", "Station", stations),
    ]
    for name, row in (layout["states"] | layout["controls"]).items():
        stem = f"{PREFIX}_{name.replace('-', '_')}"
        world = stem + "_world"
        start, run = point(layout["start_mm"]), point(row["run_vector_mm"])
        boats = [
            "(" + ", ".join(map(point, row["boats"][letter])) + ")"
            for letter in LETTERS
        ]
        proofs.append(branches(f"{stem}_fleet", "Location × Location", boats))
        proofs.append(
            f"def {world} : World := ⟨{start}, {run}, riverStations, {stem}_fleet⟩"
        )
        candidate = key(row["target_ix"])
        answer = row["answer"]
        if name in answers and answer != answers[name]:
            raise ValueError(
                "The archived boardwalk answer disagrees with the exact geometry."
            )
        proofs.append(
            theorem(
                f"{stem}_arrival",
                f"∀ station, follows {world} station ↔ station = {candidate}",
                "by intro station; cases station <;> decide",
            )
        )
        says, use = [], []
        for letter in LETTERS:
            claim = condition(
                f"worldOption {world} {candidate} {letter_key(letter)}",
                letter == answer,
            )
            t = f"{stem}_world_option_{letter.lower()}"
            proofs.append(theorem(t, claim))
            says.append(claim)
            use.append(t)
        proofs.append(theorem(f"{stem}_gt", " ∧ ".join(says), pack(use)))
    return proofs


def source_proofs(
    options: dict[str, str], labels: dict[str, str], source: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The canoe options or labels have been reordered without new proof bindings."
        )
    proofs = []
    for variant, row in source["variants"].items():
        stem = f"{PREFIX}_{variant}"
        data = stem + "_evidence"
        aperture = key(row["active"])
        chosen = row["answer"]
        if chosen != labels[variant]:
            raise ValueError("The native source and world labels differ.")
        proofs.append(
            branches(
                f"{stem}_arrivals",
                "Interval × Interval",
                ["(" + ", ".join(map(interval, x)) + ")" for x in row["arrivals"]],
            )
        )
        proofs.append(
            branches(
                f"{stem}_bands",
                "Cuts Interval",
                [
                    pack([interval(row["cuts"][letter][k]) for k in NAMES])
                    for letter in LETTERS
                ],
            )
        )
        proofs.append(
            f"def {data} : Evidence := "
            + pack(
                [
                    interval(row["grade"]),
                    interval(row["heading"]),
                    f"{stem}_arrivals",
                    aperture,
                    f"{stem}_bands",
                ]
            )
        )
        proofs.append(
            theorem(
                f"{stem}_unique",
                f"∀ k, MatchesStation {data} k → k = {data}.ring",
                "by intro k; cases k <;> decide",
            )
        )
        proofs.append(
            branches(
                f"{stem}_native",
                "Cuts Int",
                [
                    pack([str(row["witness"][letter][k]) for k in NAMES])
                    for letter in LETTERS
                ],
            )
        )
        proofs.append(
            f"def {stem}_consistent : PhotoWorld := ⟨{aperture}, fun _ => {stem}_native⟩"
        )
        proofs.append(
            theorem(
                f"{stem}_compatible",
                f"Admits {data} {stem}_consistent",
                "by\n  constructor\n  · decide\n  · intro canoe; cases canoe <;> unfold CutFits Interval.Contains <;> decide",
            )
        )
        proofs.append(
            theorem(
                f"{stem}_inhabited",
                f"∃ w, Admits {data} w",
                f"⟨{stem}_consistent, {stem}_compatible⟩",
            )
        )
        claims, use = [], []
        for letter in LETTERS:
            identifier = letter_key(letter)
            key_proof = option_name(stem, letter)
            claim = condition(f"photoOption w {identifier}", letter == chosen)
            tactic = row["verdicts"][letter]
            arithmetic = " ".join(["(by decide)"] * (5 if letter == chosen else 1))
            script = (
                "by\n"
                f"  intro w h\n  have known := {stem}_unique w.arrived h.1\n"
                "  unfold photoOption\n  rw [known]\n"
                f"  exact {tactic} ({data}.visible {identifier}) _ (h.2 {identifier}) {arithmetic}"
            )
            proofs.append(theorem(key_proof, f"∀ w, Admits {data} w → {claim}", script))
            claims.append(claim)
            use.append(f"{key_proof} w h")
        proofs.append(
            theorem(
                f"{stem}_source",
                f"∀ w, Admits {data} w → " + " ∧ ".join(claims),
                "fun w h => " + pack(use),
            )
        )
    return proofs


RECIPE = Recipe(
    QUERY,
    PREFIX,
    evidence,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
