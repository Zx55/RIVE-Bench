"""Bind ordered original images and select a private candidate packet."""

from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json

VARIANTS = ("base", "twin")


def original_images(root: Path) -> dict[str, list[dict[str, Any]]]:
    manifest = read_json(root / "inputs.json")
    return {variant: manifest[variant] for variant in VARIANTS}


def image_path(root: Path, relative: str) -> Path:
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"An original must have a relative packet path: {relative}")
    if path.parts and path.parts[0] == "private":
        raise ValueError(
            f"An authoring-only view is outside the original pool: {relative}"
        )
    return root / path


def check_images(root: Path, images: dict[str, list[dict[str, Any]]]) -> None:
    if images != original_images(root):
        raise ValueError("The frozen original list differs from the source manifest.")
    for variant in VARIANTS:
        for image in images[variant]:
            path = image_path(root, image["path"])
            if sha(path.read_bytes()) != image["sha256"]:
                raise ValueError(f"Original image changed: {path}")


def bind_question(template: dict[str, Any], view_ids: dict[str, list[int]]) -> str:
    positions = {
        variant: {view: position for position, view in enumerate(ids, start=1)}
        for variant, ids in view_ids.items()
    }
    references = {}
    for name, view in template["views"].items():
        base, twin = (positions[variant].get(view) for variant in VARIANTS)
        if base is None or base != twin:
            raise ValueError(
                f"Question view {view} must have the same position in both variants."
            )
        references[name] = base
    return template["text"].format_map(references)


def select_originals(pool: Path, view_ids: dict[str, list[int]], output: Path) -> None:
    """Copy an author-ordered subset and its world receipts before proof checking."""
    if output.exists():
        raise FileExistsError(f"Use a new candidate directory: {output}")
    if set(view_ids) != set(VARIANTS):
        raise ValueError("The selection must list view IDs for both variants.")

    manifest = read_json(pool / "inputs.json")
    candidates = original_images(pool)
    check_images(pool, candidates)
    selected = {}
    for variant in VARIANTS:
        ids = view_ids[variant]
        if (
            not isinstance(ids, list)
            or not ids
            or any(type(view) is not int or view < 1 for view in ids)
            or len(set(ids)) != len(ids)
        ):
            raise ValueError(f"Select distinct positive view IDs for {variant}.")
        images = {image["view"]: image for image in candidates[variant]}
        if len(images) != len(candidates[variant]):
            raise ValueError(f"The camera pool contains duplicate IDs for {variant}.")
        if any(view not in images for view in ids):
            raise ValueError(
                f"The selection for {variant} is outside the original camera pool."
            )
        selected[variant] = [images[view] for view in ids]

    option_key = "options" if "options" in manifest else "choices"
    world = pool / "private/world.json"
    if not world.is_file():
        raise ValueError("The camera pool is missing its private world receipt.")

    question = manifest["question"]
    config = pool / "private/case-config.json"
    resolved_config = None
    if config.is_file():
        case_config = read_json(config)
        template = case_config.pop("question_template", None)
        if template is not None:
            question = bind_question(template, view_ids)
            resolved_config = case_config | {"question": question}

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        packet = Path(temp) / "candidate"
        private = packet / "private"
        private.mkdir(parents=True)
        copyfile(world, private / "world.json")
        if resolved_config is not None:
            write_json(private / "case-config.json", resolved_config)
        elif config.is_file():
            copyfile(config, private / "case-config.json")
        assets = pool / "private/assets.json"
        if assets.is_file():
            copyfile(assets, private / "assets.json")
        for records in selected.values():
            for record in records:
                original = image_path(pool, record["path"])
                data = original.read_bytes()
                if sha(data) != record["sha256"]:
                    raise ValueError(f"Original changed during selection: {original}")
                target = image_path(packet, record["path"])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)

        write_json(
            packet / "inputs.json",
            {
                "question": question,
                option_key: manifest[option_key],
                **selected,
            },
        )
        packet.rename(output)
