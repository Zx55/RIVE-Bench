"""Assemble a Lean instance using the scene's proof recipe."""

from typing import Any

from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.recipes import recipe


def emit(scene: dict[str, Any], digest: str) -> str:
    verification = scene["verification"]
    answers = verification["archived_answers"]
    verifier = recipe(scene["case_id"])
    if verifier.multiple_select:
        for name in VARIANTS:
            answer = answers[name]
            if (
                not answer
                or answer != "".join(sorted(set(answer)))
                or set(answer) - scene["options"].keys()
            ):
                raise ValueError(
                    "Each archived answer must be an ordered set of option letters."
                )
    elif any(
        len(answers[name]) != 1 or answers[name] not in scene["options"]
        for name in VARIANTS
    ):
        raise ValueError(
            "Each archived answer must identify exactly one supported choice."
        )
    source = verification["source"]
    proofs = verifier.proofs(scene["geometry"], answers, source)
    if len(scene["options"]) == 4 and verifier.option_proofs is not None:
        proofs += verifier.option_proofs(scene["options"], answers, source)
    module = "Proof" if verifier.lean_sources is not None else "SpatialProofs"
    return (
        "\n\n".join(
            [
                f"import {module}\n\nopen SpatialProofs",
                f"-- Frozen scene JSON SHA-256: {digest}",
                "set_option maxRecDepth 4096",
                *proofs,
            ]
        )
        + "\n"
    )
