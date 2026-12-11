"""Check that matched packets use their own verified answer sets."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from spatial_benchmark.dataset.artifacts import sha, write_json
from spatial_benchmark.evaluation.packets import freeze_case, gold


class AnswerChangePacketTests(unittest.TestCase):
    def test_frozen_twin_uses_its_own_source_verdict(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            item = root / "item"
            item.mkdir()
            manifest = item / "item.json"
            original = b"test image"
            (item / "01.png").write_bytes(original)
            write_json(
                manifest,
                {
                    "question": "Which opening is clear?",
                    "options": {letter: letter for letter in "ABCD"},
                    "images": [{"path": "01.png", "sha256": sha(original)}],
                },
            )
            proof = root / "receipt.json"
            receipt = {
                "case_id": "test_case",
                "source_results": {"base": "conditional", "twin": "conditional"},
                "archived_answers": {"base": "A", "twin": "B"},
            }
            write_json(proof, receipt)
            row = {
                "number": 1,
                "case_id": "test_case",
                "tier_target": "easy",
                "item": str(item),
                "manifest_sha256": sha(manifest.read_bytes()),
                "proof": str(proof),
                "proof_sha256": sha(proof.read_bytes()),
            }

            base = freeze_case(row, root / "base")
            twin = freeze_case(row | {"proof_variant": "twin"}, root / "twin")
            self.assertEqual(gold(base), "A")
            self.assertEqual(gold(twin), "B")

            receipt["source_results"]["twin"] = "unverified"
            write_json(proof, receipt)
            with self.assertRaisesRegex(ValueError, "Proof changed before freeze"):
                freeze_case(row | {"proof_variant": "twin"}, root / "changed")
            with self.assertRaisesRegex(ValueError, "No checked source label"):
                gold(twin | {"proof_sha256": sha(proof.read_bytes())})
