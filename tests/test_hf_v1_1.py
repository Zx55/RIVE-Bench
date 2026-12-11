"""Check the release adapter against the existing evaluation packet contract."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Self
from unittest import TestCase
from unittest.mock import patch

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.evaluation import hf_v1_1
from spatial_benchmark.evaluation.direct.runner import prepare
from spatial_benchmark.evaluation.packets import gold


class HuggingFaceBoardTests(TestCase):
    def setUp(self: Self) -> None:
        self.pixels = b"original PNG bytes"
        self.question = "Which markers qualify?"
        self.options = {letter: f"Marker {letter}" for letter in "ABCD"}
        self.row = {
            "id": "001",
            "question": self.question,
            "options": self.options,
            "answer_format": "multiple_select",
            "image_order": ["001/01.png"],
            "images": [{"bytes": self.pixels, "path": "001/01.png"}],
        }
        self.manifest = json.dumps(
            {
                "question": self.question,
                "options": self.options,
                "answer_format": "multiple_select",
                "images": [{"path": "01.png", "sha256": sha(self.pixels)}],
            }
        ).encode()
        receipt = json.dumps(
            {
                "case_id": "markers",
                "source_results": {"base": "conditional"},
                "archived_answers": {"base": "AC"},
            }
        ).encode()
        entry = {
            "number": 1,
            "case_id": "markers",
            "tier_target": "hard",
            "manifest_sha256": sha(self.manifest),
            "proof_sha256": sha(receipt),
        }
        self.files = {
            f"{hf_v1_1.SOURCE}/manifest.json": json.dumps({"cases": [entry]}).encode(),
            f"{hf_v1_1.SOURCE}/public/001/item.json": self.manifest,
            f"{hf_v1_1.SOURCE}/proofs/001/receipt.json": receipt,
            "answers.json": b'{"001":"AC"}',
        }

    def test_prepare_keeps_scoring_receipt_out_of_solver_inputs(self: Self) -> None:
        with (
            TemporaryDirectory() as temporary,
            patch.object(hf_v1_1, "download", side_effect=self.files.__getitem__),
            patch.object(hf_v1_1, "release_rows", return_value=[self.row]),
        ):
            directory = Path(temporary)
            board = hf_v1_1.build_board(directory / "board", [1], [])
            run = directory / "run"
            prepare(board, run)

            public = run / "inputs/001"
            self.assertEqual(
                {path.name for path in public.iterdir()}, {"item.json", "01.png"}
            )
            self.assertEqual((public / "item.json").read_bytes(), self.manifest)
            self.assertEqual((public / "01.png").read_bytes(), self.pixels)
            row = read_json(run / "run.json")["cases"][0]
            self.assertEqual(gold(row), "AC")
            self.assertTrue(Path(row["proof"]).is_relative_to(board.parent / "private"))

    def test_changed_image_leaves_no_board(self: Self) -> None:
        changed = self.row | {"images": [{"bytes": b"changed", "path": "001/01.png"}]}
        with (
            TemporaryDirectory() as temporary,
            patch.object(hf_v1_1, "download", side_effect=self.files.__getitem__),
            patch.object(hf_v1_1, "release_rows", return_value=[changed]),
        ):
            output = Path(temporary) / "board"
            with self.assertRaisesRegex(ValueError, "Original image changed"):
                hf_v1_1.build_board(output, [1], [])
            self.assertFalse(output.exists())
