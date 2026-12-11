"""Bind optical render measurements and checked option margins."""

from collections.abc import Callable
from pathlib import Path

from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Record
from .bounds import Band

VARIANTS = ("base", "twin")
LETTERS = "ABCD"
SourceReader = Callable[[Path, list[Record], Record], tuple[Record, dict[str, Band]]]


def with_bounds(
    root: Path,
    layout: Record,
    world: Record,
    read: SourceReader,
    scale: int,
) -> Record:
    views = original_images(root)
    captures = {(item["variant"], item["view"]): item for item in world["captures"]}
    result = {}
    for variant in VARIANTS:
        photos = views[variant]
        if [item["view"] for item in photos] != layout["core"]:
            raise ValueError("The source images must retain the reviewed view order.")
        for photo in photos:
            if captures[variant, photo["view"]]["sha256"] != photo["sha256"]:
                raise ValueError(
                    "The source image hash differs from its Blender receipt."
                )
        observations, bands = read(root, photos, layout)
        sign_reads = {key: bound.outward(scale) for key, bound in bands.items()}
        if any(low <= 0 <= high for low, high in sign_reads.values()):
            raise ValueError(f"Unresolved option interval in {variant}: {sign_reads!r}")
        answer = "".join(k for k in LETTERS if sign_reads[k][0] > 0)
        result[variant] = {
            "answer": answer,
            "observations": observations,
            "option_bounds": sign_reads,
            "scale": scale,
            "hashes": [item["sha256"] for item in photos],
        }
    return result


def labels(world: Record) -> dict[str, str]:
    return world["answers"]


def check_layout(layout: Record, world: Record) -> list[str]:
    if world["authored_layout"] != layout:
        raise ValueError("The captured world differs from the reviewed layout.")
    if set(world["worlds"]) != set(layout["worlds"]) or not world["captures"]:
        raise ValueError("The renderer did not archive each optical fixture state.")
    return [
        "Matching shared authored geometry and an evaluated Blender capture receipt for every source role."
    ]


def theorem(name: str, claim: str, tactic: str = "by decide") -> str:
    return f"theorem {name} : {claim} := {tactic}\n#print axioms {name}"


def finite_verdict_lines(
    prefix: str,
    world_symbol: str,
    answers: dict[str, str],
    evidence: Record,
) -> list[str]:
    """Check exact integer margins and universally certify their source intervals."""
    lines = []
    for variant, answer in answers.items():
        mark = f"{prefix}_{variant}"
        metrics = [f"{world_symbol} {mark}_world {index}" for index in range(4)]
        bounds = evidence[variant]["option_bounds"]
        if answer != evidence[variant]["answer"]:
            raise ValueError(f"Measured and authored labels disagree in {variant}.")
        seen = [
            f"({bounds[key][0]} : Int) ≤ {term} ∧ {term} ≤ {bounds[key][1]}"
            for key, term in zip(LETTERS, metrics, strict=True)
        ]
        verdicts = [
            f"0 < {term}" if key in answer else f"{term} < 0"
            for key, term in zip(LETTERS, metrics, strict=True)
        ]
        source_seen = [
            f"({bounds[key][0]} : Int) ≤ {var} ∧ {var} ≤ {bounds[key][1]}"
            for key, var in zip(LETTERS, "abcd", strict=True)
        ]
        source_verdicts = [
            f"0 < {var}" if key in answer else f"{var} < 0"
            for key, var in zip(LETTERS, "abcd", strict=True)
        ]
        lines.extend(
            (
                theorem(f"{mark}_gt", " ∧ ".join(verdicts)),
                theorem(f"{mark}_source_nonvacuous", " ∧ ".join(seen)),
                theorem(
                    f"{mark}_source",
                    "∀ (a b c d : Int), "
                    + " → ".join(source_seen + [" ∧ ".join(source_verdicts)]),
                    "by intros; omega",
                ),
            )
        )
        for key, measured, result in zip(
            LETTERS, source_seen, source_verdicts, strict=True
        ):
            var = key.lower()
            lines.append(
                theorem(
                    option_name(mark, key),
                    f"∀ ({var} : Int), {measured} → {result}",
                    "by intros; omega",
                )
            )
    return lines
