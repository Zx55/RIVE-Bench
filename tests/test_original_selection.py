"""Keep the camera pool, selected evidence, and private receipts distinct."""

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Self
from unittest import TestCase

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.dataset.packets.originals import VARIANTS, select_originals


class OriginalSelectionTests(TestCase):
    def setUp(self: Self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.pool = Path(temporary.name) / "pool"
        self.output = Path(temporary.name) / "candidate"
        private = self.pool / "private"
        private.mkdir(parents=True)
        write_json(private / "world.json", {"receipt": "world"})
        write_json(private / "assets.json", {"catalogues": {}})
        (private / "held-out.png").write_bytes(b"oracle pixels")

        originals = {}
        for variant in VARIANTS:
            folder = self.pool / variant
            folder.mkdir()
            records = []
            for view in (1, 2, 3):
                name = f"{variant}/{view:02d}.png"
                data = name.encode()
                (self.pool / name).write_bytes(data)
                records.append({"view": view, "path": name, "sha256": sha(data)})
            originals[variant] = records

        write_json(
            self.pool / "inputs.json",
            {
                "question": "Which way?",
                "options": {"A": "Left"},
                "held_out": "private/held-out.png",
                **originals,
            },
        )
        write_json(self.pool / "observations.json", {"scope": "camera pool"})

    def test_selection_preserves_order_and_copies_only_bound_originals(
        self: Self,
    ) -> None:
        select_originals(self.pool, {"base": [3, 1], "twin": [2]}, self.output)
        candidate = read_json(self.output / "inputs.json")
        self.assertEqual([view["view"] for view in candidate["base"]], [3, 1])
        self.assertEqual(
            {file.name for file in (self.output / "base").iterdir()},
            {"03.png", "01.png"},
        )
        self.assertEqual(
            {file.name for file in (self.output / "twin").iterdir()}, {"02.png"}
        )
        self.assertEqual(
            read_json(self.output / "private/world.json"), {"receipt": "world"}
        )
        self.assertEqual(
            read_json(self.output / "private/assets.json"), {"catalogues": {}}
        )
        self.assertFalse((self.output / "private/held-out.png").exists())
        self.assertFalse((self.output / "observations.json").exists())

    def test_resolves_question_references_to_selected_image_positions(
        self: Self,
    ) -> None:
        config = self.pool / "private/case-config.json"
        write_json(
            config,
            {
                "question": "Which way?",
                "question_template": {
                    "text": "Stand at the mat in Image {mat}.",
                    "views": {"mat": 3},
                },
            },
        )
        with self.assertRaisesRegex(ValueError, "same position in both variants"):
            select_originals(self.pool, {"base": [1, 3], "twin": [3, 1]}, self.output)
        with self.assertRaisesRegex(ValueError, "same position in both variants"):
            select_originals(self.pool, {"base": [1, 3], "twin": [1, 2]}, self.output)
        self.assertFalse(self.output.exists())

        select_originals(self.pool, {"base": [1, 3], "twin": [2, 3]}, self.output)
        expected = "Stand at the mat in Image 2."
        self.assertEqual(read_json(self.output / "inputs.json")["question"], expected)
        self.assertEqual(
            read_json(self.output / "private/case-config.json"), {"question": expected}
        )

    def test_rejects_unknown_views_and_stale_hashes(self: Self) -> None:
        with self.assertRaisesRegex(ValueError, "outside the original camera pool"):
            select_originals(self.pool, {"base": [1, 4], "twin": [2]}, self.output)
        self.assertFalse(self.output.exists())

        (self.pool / "base/01.png").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Original image changed"):
            select_originals(self.pool, {"base": [1], "twin": [2]}, self.output)
        self.assertFalse(self.output.exists())
