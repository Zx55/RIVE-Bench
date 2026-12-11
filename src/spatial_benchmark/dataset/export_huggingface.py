"""Export the frozen RIVE-Bench public packets to Hugging Face Parquet."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq
from datasets import Features, Image, List, Value

from spatial_benchmark.dataset.artifacts import read_json, sha

ITEM_IDS = [f"{number:03d}" for number in range(1, 201)]
OPTIONS = "ABCD"
ANSWER_FORMATS = {"single_choice", "multiple_select"}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

FEATURES = Features(
    {
        "id": Value("string"),
        "question": Value("string"),
        "options": {letter: Value("string") for letter in OPTIONS},
        "answer_format": Value("string"),
        "image_order": List(Value("string")),
        "images": List(Image()),
    },
)


def export_item(
    public: Path,
    source: Path,
    item_id: str,
    release: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    item_dir = public / item_id
    manifest = (item_dir / "item.json").read_bytes()
    source_manifest = (source / "public" / item_id / "item.json").read_bytes()
    if manifest != source_manifest or sha(manifest) != release["manifest_sha256"]:
        raise ValueError(f"Public manifest changed for item {item_id}.")

    item = json.loads(manifest)
    options = item["options"]
    # The frozen evaluation protocol defaults missing formats to single_choice.
    answer_format = item.get("answer_format", "single_choice")
    if tuple(options) != tuple(OPTIONS) or answer_format not in ANSWER_FORMATS:
        raise ValueError(f"Unsupported options or answer format for item {item_id}.")

    image_records = []
    images = []
    for record in item["images"]:
        filename = record["path"]
        if Path(filename).name != filename or Path(filename).suffix != ".png":
            raise ValueError(
                f"Expected a public PNG filename for item {item_id}: {filename}"
            )

        pixels = (item_dir / filename).read_bytes()
        if not pixels.startswith(PNG_SIGNATURE) or sha(pixels) != record["sha256"]:
            raise ValueError(f"Original PNG changed: {item_dir / filename}")

        path = f"{item_id}/{filename}"
        image_records.append({"path": path, "sha256": record["sha256"]})
        images.append({"path": path, "bytes": pixels})

    image_order = [record["path"] for record in image_records]
    if not image_order or len(image_order) != len(set(image_order)):
        raise ValueError(f"Missing or repeated image paths for item {item_id}.")

    row = {
        "id": item_id,
        "question": item["question"],
        "options": options,
        "answer_format": answer_format,
        "image_order": image_order,
        "images": images,
    }
    item_manifest = {"id": item_id, "image_order": image_order, "images": image_records}
    if tier := release.get("tier_target"):
        item_manifest["difficulty"] = tier

    return row, item_manifest


def export(public: Path, source: Path, output: Path) -> None:
    board = read_json(source / "manifest.json")
    entries = board["cases"]
    by_id = {f"{entry['number']:03d}": entry for entry in entries}
    key = (source / "answers.json").read_bytes()
    answers = json.loads(key)
    if sorted(by_id) != ITEM_IDS or len(entries) != len(ITEM_IDS):
        raise ValueError(
            "The release manifest must contain each of items 001–200 once."
        )
    if sorted(answers) != ITEM_IDS:
        raise ValueError("The answer key must cover items 001–200.")

    shard_count = 4
    rows_per_shard = len(ITEM_IDS) // shard_count
    rows_per_group = 8
    shard_names = [
        f"test-{index:05d}-of-{shard_count:05d}.parquet" for index in range(shard_count)
    ]
    data_dir = output / "data"
    unexpected = {path.name for path in data_dir.glob("*.parquet")} - set(shard_names)
    if unexpected:
        raise ValueError(
            f"Other Parquet files match the test split: {sorted(unexpected)}"
        )

    output.mkdir(parents=True, exist_ok=True)
    schema = FEATURES.arrow_schema
    with TemporaryDirectory(prefix=".parquet-export-", dir=output) as temp:
        stage = Path(temp)
        items_path = stage / "items.jsonl"
        with items_path.open("w", encoding="utf-8") as items_file:
            for index, shard in enumerate(shard_names):
                start = index * rows_per_shard
                item_ids = ITEM_IDS[start : start + rows_per_shard]
                with pq.ParquetWriter(
                    stage / shard,
                    schema,
                    compression="zstd",
                    use_dictionary=False,
                    write_statistics=["id"],
                ) as writer:
                    for offset in range(0, len(item_ids), rows_per_group):
                        rows = []
                        for item_id in item_ids[offset : offset + rows_per_group]:
                            row, item_manifest = export_item(
                                public,
                                source,
                                item_id,
                                by_id[item_id],
                            )
                            rows.append(row)
                            items_file.write(json.dumps(item_manifest) + "\n")
                        writer.write_table(pa.Table.from_pylist(rows, schema=schema))

        (stage / "answers.json").write_bytes(key)
        data_dir.mkdir(exist_ok=True)
        manifests_dir = output / "manifests"
        manifests_dir.mkdir(exist_ok=True)
        for shard in shard_names:
            (stage / shard).replace(data_dir / shard)
        items_path.replace(manifests_dir / "items.jsonl")
        (stage / "answers.json").replace(output / "answers.json")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "public", type=Path, help="Frozen public packets with original PNGs"
    )
    parser.add_argument("source", type=Path, help="Staged RIVE-Bench source release")
    parser.add_argument("output", type=Path, help="Local Hugging Face dataset root")
    args = parser.parse_args()
    export(args.public, args.source, args.output)


if __name__ == "__main__":
    main()
