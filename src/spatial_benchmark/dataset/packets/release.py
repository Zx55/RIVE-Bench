"""Package the proved originals and any reviewed supplementary views."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.dataset.packets.originals import (
    VARIANTS,
    bind_question,
    check_images,
    image_path,
)
from spatial_benchmark.verification.check import source_results
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipes import recipe


def reviewed_release_images(
    pool: Path,
    state: dict[str, Any],
    review: dict[str, Any],
    core: list[dict[str, Any]],
    variant: str,
) -> list[dict[str, Any]]:
    inputs = (pool / "inputs.json").read_bytes()
    capture_receipt = (pool / "private/captures.json").read_bytes()
    world = (pool / "private/world.json").read_bytes()
    if (
        sha(inputs) != review["pool_inputs_sha256"]
        or sha(capture_receipt) != review["pool_captures_sha256"]
    ):
        raise ValueError("The full-packet review must bind the rendered pool.")
    if sha(world) != state["verification"]["world_receipt_sha256"]:
        raise ValueError("Supplementary images must come from the checked world.")

    manifest = json.loads(inputs)
    captures = json.loads(capture_receipt)
    if captures["case_id"] != state["case_id"]:
        raise ValueError(
            "The full-packet render receipt must refer to the checked case."
        )
    candidates = manifest[variant]
    available = {record["view"]: record for record in candidates}
    selected = review["view_ids"]
    if (
        len(available) != len(candidates)
        or not isinstance(selected, list)
        or any(type(view) is not int or view not in available for view in selected)
        or len(set(selected)) != len(selected)
    ):
        raise ValueError("Review distinct view IDs from the checked variant's pool.")

    images = [available[view] for view in selected]
    allowed_captures = {
        (capture["view"], capture["path"], capture["sha256"])
        for capture in captures["captures"]
        if capture["variant"] == variant and capture["private"] is False
    }
    if any(
        (image["view"], image["path"], image["sha256"]) not in allowed_captures
        for image in images
    ):
        raise ValueError(
            "All released photos must be eligible captures of this variant."
        )
    core_views = {record["view"] for record in core}
    if [record for record in images if record["view"] in core_views] != core:
        raise ValueError("The full packet must preserve the proved originals in order.")
    if len({record["sha256"] for record in images}) != len(images):
        raise ValueError("The full packet must contain distinct photographs.")

    extra_views = {str(view) for view in selected if view not in core_views}
    roles = review["supplementary_views"]
    if (
        not extra_views
        or set(roles) != extra_views
        or not all(isinstance(role, str) and role.strip() for role in roles.values())
    ):
        raise ValueError("Record what each supplementary view shows and may suggest.")

    question = manifest["question"]
    config = pool / "private/case-config.json"
    if config.is_file():
        template = read_json(config).get("question_template")
        if template is not None:
            question = bind_question(template, {name: selected for name in VARIANTS})
    if (
        question != state["question"]
        or manifest.get("options", manifest.get("choices")) != state["options"]
    ):
        raise ValueError(
            "The full packet must preserve the proved question and options."
        )
    return images


def freeze_item(
    scene: Path,
    receipt: Path,
    review: Path,
    source: Path,
    variant: str,
    output: Path,
    *,
    release_pool: Path | None = None,
) -> None:
    if output.exists():
        raise FileExistsError(f"Use a new release directory: {output}")

    digest = sha(scene.read_bytes())
    state, proof, witness = map(read_json, (scene, receipt, review))
    if any(record["scene_sha256"] != digest for record in (proof, witness)):
        raise ValueError(
            "The proof and minimality review must bind the selected scene."
        )
    case = state["case_id"]
    verifier = recipe(case)
    if proof["case_id"] != case:
        raise ValueError("The proof receipt refers to another case.")
    if source_results(case, proof["axioms"])[variant] != "conditional":
        raise ValueError("The selected originals need a full source theorem.")
    if len(state["options"]) == 4:
        prefix = f"{verifier.prefix}_{variant}"
        if any(
            option_name(prefix, letter) not in proof["axioms"]
            for letter in state["options"]
        ):
            raise ValueError(
                "The selected originals need a Lean verdict for every option."
            )
    answers = state["verification"]["archived_answers"]
    if proof["archived_answers"] != answers:
        raise ValueError("The proof receipt labels differ from the checked scene.")
    if witness["variant"] != variant:
        raise ValueError("The minimality review must refer to the selected variant.")
    if witness["source_only_answer"] != answers[variant]:
        raise ValueError("The source-only review disagrees with the checked answer.")

    originals = state["verification"]["originals"]
    check_images(source, originals)
    images = originals[variant]
    view_ids = {str(image["view"]) for image in images}
    if not images or len(view_ids) != len(images):
        raise ValueError("The selected originals need distinct view IDs.")
    omissions = witness["without_view"]
    if set(omissions) != view_ids or not all(
        isinstance(reason, str) and reason.strip() for reason in omissions.values()
    ):
        raise ValueError("Record what fails when each selected image is omitted.")
    if witness["smallest_in_reviewed_camera_pool"] is not True:
        raise ValueError("Resolve the smaller candidate subsets before release.")

    full_packet = witness.get("full_packet")
    if (full_packet is None) != (release_pool is None):
        raise ValueError("A full-packet review and its render pool are both required.")
    if release_pool is not None:
        images = reviewed_release_images(
            release_pool, state, full_packet, images, variant
        )
        source = release_pool

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        packet = Path(temp) / "item"
        packet.mkdir()
        ordered = []
        for position, image in enumerate(images, 1):
            data = image_path(source, image["path"]).read_bytes()
            if sha(data) != image["sha256"]:
                raise ValueError(f"An original changed during export: {image['path']}")
            filename = f"{position:02d}.png"
            (packet / filename).write_bytes(data)
            ordered.append({"path": filename, "sha256": image["sha256"]})

        write_json(
            packet / "item.json",
            {
                "question": state["question"],
                "options": state["options"],
                "images": ordered,
                **(
                    {"answer_format": "multiple_select"}
                    if verifier.multiple_select
                    else {}
                ),
            },
        )
        packet.rename(output)
