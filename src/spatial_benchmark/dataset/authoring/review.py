"""Read and review an ordered candidate image pool."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import CaseDefinition, PoolReview, Record
from spatial_benchmark.dataset.packets.originals import VARIANTS


def read_pool(
    case: CaseDefinition, output: Path, stage: str
) -> dict[str, list[Record]]:
    receipt = output / "private/captures.json"
    expected = None
    if receipt.exists():
        manifest = read_json(receipt)
        # Old pools may have no capture receipt. Preserve the renderer's path
        # and hash binding wherever a receipt is available.
        if (
            manifest.get("case_id", case.id) != case.id
            or manifest.get("stage", stage) != stage
        ):
            raise ValueError("The capture receipt belongs to another case or stage.")
        expected = {
            (record["variant"], record["view"]): record
            for record in manifest["captures"]
            if not record["private"]
        }
    if not (output / "private/world.json").is_file():
        raise ValueError("The render pool is missing its private world receipt.")

    originals: dict[str, list[Record]] = {variant: [] for variant in VARIANTS}
    for capture in case.captures(stage):
        if capture.private:
            continue
        path = output / capture.relative_path
        record = {
            "view": capture.view.id,
            "path": capture.relative_path.as_posix(),
            "sha256": sha(path.read_bytes()),
        }
        if expected is not None:
            rendered = expected.get((capture.variant, capture.view.id), {})
            if any(rendered.get(key) != value for key, value in record.items()):
                raise ValueError(
                    f"Candidate image differs from its render receipt: {path}"
                )
        originals[capture.variant].append(record)
    return originals


def save_preview(case: CaseDefinition, review: PoolReview) -> None:
    names = {view.id: view.name for view in case.views(review.stage)}
    columns = min(3, len(names))
    rows_per_variant = (len(names) + columns - 1) // columns
    panel = Image.new(
        "RGB",
        (400 * columns, 305 * rows_per_variant * len(review.originals)),
        "#f3f1ea",
    )
    draw = ImageDraw.Draw(panel)
    font = ImageFont.truetype("DejaVuSans.ttf", 17)
    for variant_index, (variant, originals) in enumerate(review.originals.items()):
        for index, record in enumerate(originals):
            row = variant_index * rows_per_variant + index // columns
            x, y = 400 * (index % columns) + 7, 305 * row + 7
            with Image.open(review.root / record["path"]) as loaded:
                image = loaded.convert("RGB")
            image.thumbnail((385, 261), Image.Resampling.LANCZOS)
            panel.paste(image, (x, y + 25))
            view = record["view"]
            draw.text(
                (x, y),
                f"{variant.title()} {view} · {names[view]}",
                fill="#293940",
                font=font,
            )
    panel.save(review.root / "review-panel.jpg", quality=94)
