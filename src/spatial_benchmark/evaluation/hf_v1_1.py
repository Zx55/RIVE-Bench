"""Build a local evaluation board from the frozen Hugging Face v1.1 release."""

import argparse
import json
from collections.abc import Iterable
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from spatial_benchmark.dataset.artifacts import sha, write_json
from spatial_benchmark.evaluation.packets import gold

DATASET = "zx55/RIVE-Bench"
REVISION = "v1.1"
SPLIT = "test"
SOURCE = "reproduction/rivebench-source"


def download(filename: str) -> bytes:
    from huggingface_hub import hf_hub_download

    return Path(
        hf_hub_download(DATASET, filename, repo_type="dataset", revision=REVISION)
    ).read_bytes()


def release_rows(
    identifiers: list[str], parquet: list[Path]
) -> Iterable[dict[str, Any]]:
    from datasets import Image, Sequence, load_dataset

    filters = [("id", "in", identifiers)]
    if parquet:
        rows = load_dataset(
            "parquet",
            data_files={SPLIT: [str(path) for path in parquet]},
            split=SPLIT,
            streaming=True,
            filters=filters,
        )
    else:
        rows = load_dataset(
            DATASET, revision=REVISION, split=SPLIT, streaming=True, filters=filters
        )
    return rows.cast_column("images", Sequence(Image(decode=False)))


def write_item(
    released: dict[str, Any], manifest: bytes, destination: Path
) -> None:
    item = json.loads(manifest)
    identifier = released["id"]
    records = item["images"]
    filenames = [record["path"] for record in records]
    if (
        any(Path(name).name != name or not name.endswith(".png") for name in filenames)
        or len(set(filenames)) != len(filenames)
        or not filenames
        or released["image_order"] != [f"{identifier}/{name}" for name in filenames]
        or len(released["images"]) != len(filenames)
        or released["question"] != item["question"]
        or released["options"] != item["options"]
        or released["answer_format"] != item.get("answer_format", "single_choice")
    ):
        raise ValueError(f"Parquet row {identifier} differs from its frozen item.")

    destination.mkdir(parents=True)
    (destination / "item.json").write_bytes(manifest)
    for original, record in zip(released["images"], records, strict=True):
        pixels = original["bytes"]
        if pixels is None or sha(pixels) != record["sha256"]:
            raise ValueError(f"Original image changed: {identifier}/{record['path']}")
        (destination / record["path"]).write_bytes(pixels)


def build_board(output: Path, cases: list[int], parquet: list[Path]) -> Path:
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"Use a new board directory: {output}")

    archive = json.loads(download(f"{SOURCE}/manifest.json"))
    entries = {f"{row['number']:03d}": row for row in archive["cases"]}
    selected = [f"{number:03d}" for number in cases] if cases else list(entries)
    if len(selected) != len(set(selected)) or not set(selected) <= entries.keys():
        raise ValueError("Select distinct question IDs from the v1.1 test split.")

    answers = json.loads(download("answers.json"))
    pending = set(selected)
    board_rows = []
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temporary:
        stage = Path(temporary) / "board"
        for released in release_rows(selected, parquet):
            identifier = released["id"]
            if identifier not in pending:
                raise ValueError(f"Unexpected or repeated Parquet row {identifier}.")
            pending.remove(identifier)

            row = entries[identifier]
            item = Path("public") / identifier
            proof = Path("private/proofs") / identifier / "receipt.json"
            manifest = download(f"{SOURCE}/{item.as_posix()}/item.json")
            receipt = download(f"{SOURCE}/proofs/{identifier}/receipt.json")
            if (
                sha(manifest) != row["manifest_sha256"]
                or sha(receipt) != row["proof_sha256"]
            ):
                raise ValueError(
                    f"Published item or proof changed for case {identifier}."
                )

            write_item(released, manifest, stage / item)
            (stage / proof).parent.mkdir(parents=True)
            (stage / proof).write_bytes(receipt)
            if gold(row | {"proof": str(stage / proof)}) != answers[identifier]:
                raise ValueError(
                    f"Published proof and answer key disagree for {identifier}."
                )
            board_rows.append(
                row | {"item": str(output / item), "proof": str(output / proof)}
            )

        if pending:
            raise ValueError(f"Missing Parquet rows: {', '.join(sorted(pending))}.")
        write_json(
            stage / "board.json",
            {
                "source": {"dataset": DATASET, "revision": REVISION, "split": SPLIT},
                "cases": sorted(board_rows, key=lambda row: row["number"]),
            },
        )
        stage.rename(output)
    return output / "board.json"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for the local board.")
    parser.add_argument(
        "--case",
        type=int,
        action="append",
        default=[],
        help="Question number, repeatable. Defaults to the full test split.",
    )
    parser.add_argument(
        "--parquet",
        type=Path,
        action="append",
        default=[],
        help="Read PNGs from a local v1.1 Parquet file, repeatable.",
    )
    args = parser.parse_args()
    try:
        board = build_board(args.output, args.case, args.parquet)
    except ModuleNotFoundError as error:
        if error.name not in {"datasets", "huggingface_hub"}:
            raise
        parser.error("Install the Hugging Face loader with pip install 'datasets>=4'.")
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))
    print(f"Prepared evaluation board at {board}")


if __name__ == "__main__":
    main()
