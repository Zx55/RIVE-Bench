"""Regression checks for the authoring-to-evaluation boundary."""

import base64
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Self
from unittest import TestCase
from unittest.mock import patch

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.dataset.packets.release import freeze_item
from spatial_benchmark.evaluation.client import frozen_messages
from spatial_benchmark.verification.lean.emit import emit


class ReleasePacketTests(TestCase):
    def setUp(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.scene = self.root / "scene.json"
        self.receipt = self.root / "receipt.json"
        self.review = self.root / "review.json"
        self.export = self.root / "public"

        images = []
        for order in (3, 1):
            data = f"image data {order}".encode()
            name = f"original-{order}.png"
            (self.root / name).write_bytes(data)
            images.append({"view": order, "path": name, "sha256": sha(data)})
        originals = {"base": images, "twin": images}
        labels = {"base": "A", "twin": "B"}
        write_json(self.root / "inputs.json", originals)
        write_json(
            self.scene,
            {
                "case_id": "fit",
                "question": "Does it fit?",
                "options": {"A": "Yes", "B": "No"},
                "verification": {"originals": originals, "archived_answers": labels},
            },
        )
        digest = sha(self.scene.read_bytes())
        write_json(
            self.receipt,
            {
                "case_id": "fit",
                "scene_sha256": digest,
                "archived_answers": labels,
                "axioms": {"fit_base_gt": [], "fit_twin_gt": [], "fit_base_source": []},
            },
        )
        write_json(
            self.review,
            {
                "scene_sha256": digest,
                "variant": "base",
                "source_only_answer": "A",
                "smallest_in_reviewed_camera_pool": True,
                "without_view": {"1": "Missing box size", "3": "Missing bay depth"},
            },
        )

    def freeze(self) -> None:
        freeze_item(
            self.scene, self.receipt, self.review, self.root, "base", self.export
        )

    def test_exports_only_frozen_question_options_and_images_in_order(self) -> None:
        self.freeze()
        item = read_json(self.export / "item.json")
        self.assertEqual(set(item), {"question", "options", "images"})
        self.assertEqual(
            (self.export / item["images"][0]["path"]).read_bytes(), b"image data 3"
        )
        self.assertEqual(
            (self.export / item["images"][1]["path"]).read_bytes(), b"image data 1"
        )

    def test_evaluator_numbers_exact_public_packet_in_order(self: Self) -> None:
        self.freeze()
        messages = frozen_messages(self.export)
        content = messages[0]["content"]
        self.assertEqual(
            content[:-1:2],
            [{"type": "text", "text": "Image 1"}, {"type": "text", "text": "Image 2"}],
        )
        embedded = [
            base64.b64decode(image["image_url"]["url"].split(",", 1)[1])
            for image in content[1:-1:2]
        ]
        self.assertEqual(embedded, [b"image data 3", b"image data 1"])
        self.assertIn("Does it fit?\n\nA. Yes\nB. No", content[-1]["text"])

    def test_rejects_partial_proof_or_changed_original(self) -> None:
        proof = read_json(self.receipt)
        proof["axioms"]["fit_base_source_horizontal"] = proof["axioms"].pop(
            "fit_base_source"
        )
        write_json(self.receipt, proof)
        with self.assertRaisesRegex(ValueError, "full source theorem"):
            self.freeze()
        self.assertFalse(self.export.exists())

        proof["axioms"]["fit_base_source"] = proof["axioms"].pop(
            "fit_base_source_horizontal"
        )
        write_json(self.receipt, proof)
        (self.root / "original-3.png").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Original image changed"):
            self.freeze()
        self.assertFalse(self.export.exists())

    def test_four_options_require_individual_lean_verdicts(self: Self) -> None:
        scene = read_json(self.scene)
        scene["options"].update({"C": "Another outcome", "D": "Insufficient evidence"})
        write_json(self.scene, scene)
        digest = sha(self.scene.read_bytes())
        witness = read_json(self.review)
        write_json(self.review, witness | {"scene_sha256": digest})
        proof = read_json(self.receipt) | {"scene_sha256": digest}
        for letter in "abc":
            proof["axioms"][f"fit_base_option_{letter}"] = []
        write_json(self.receipt, proof)

        with self.assertRaisesRegex(ValueError, "Lean verdict for every option"):
            self.freeze()
        self.assertFalse(self.export.exists())

        proof["axioms"]["fit_base_option_d"] = []
        write_json(self.receipt, proof)
        self.freeze()
        self.assertEqual(
            read_json(self.export / "item.json")["options"], scene["options"]
        )

    def prepare_supplementary_pool(self: Self) -> Path:
        pool = self.root / "pool"
        private = pool / "private"
        private.mkdir(parents=True)
        world = private / "world.json"
        write_json(world, {"case_id": "fit"})

        scene = read_json(self.scene)
        scene["verification"]["world_receipt_sha256"] = sha(world.read_bytes())
        write_json(self.scene, scene)
        scene_hash = sha(self.scene.read_bytes())
        write_json(self.receipt, read_json(self.receipt) | {"scene_sha256": scene_hash})

        originals = read_json(self.root / "inputs.json")
        for image in originals["base"]:
            path = image["path"]
            (pool / path).write_bytes((self.root / path).read_bytes())
        data = b"alternate genuine photo"
        (pool / "original-4.png").write_bytes(data)
        originals["base"].append(
            {"view": 4, "path": "original-4.png", "sha256": sha(data)}
        )
        inputs = pool / "inputs.json"
        write_json(
            inputs,
            originals | {"question": scene["question"], "options": scene["options"]},
        )
        captures = private / "captures.json"
        write_json(
            captures,
            {
                "case_id": "fit",
                "captures": [
                    image | {"variant": variant, "private": False}
                    for variant, images in originals.items()
                    for image in images
                ],
            },
        )
        write_json(
            self.review,
            read_json(self.review)
            | {
                "scene_sha256": scene_hash,
                "full_packet": {
                    "pool_inputs_sha256": sha(inputs.read_bytes()),
                    "pool_captures_sha256": sha(captures.read_bytes()),
                    "view_ids": [3, 4, 1],
                    "supplementary_views": {"4": "Shows the handle without depth."},
                },
            },
        )
        return pool

    def freeze_with_pool(self: Self, pool: Path) -> None:
        freeze_item(
            self.scene,
            self.receipt,
            self.review,
            self.root,
            "base",
            self.export,
            release_pool=pool,
        )

    def test_exports_reviewed_supplementary_views_without_roles(self: Self) -> None:
        pool = self.prepare_supplementary_pool()
        self.freeze_with_pool(pool)
        item = read_json(self.export / "item.json")
        self.assertEqual(set(item), {"question", "options", "images"})
        images = [
            (self.export / record["path"]).read_bytes() for record in item["images"]
        ]
        self.assertEqual(
            images, [b"image data 3", b"alternate genuine photo", b"image data 1"]
        )

    def test_rejects_out_of_order_or_private_supplementary_capture(self: Self) -> None:
        pool = self.prepare_supplementary_pool()
        witness = read_json(self.review)
        release = witness["full_packet"]
        release["view_ids"] = [1, 4, 3]
        write_json(self.review, witness)
        with self.assertRaisesRegex(
            ValueError, "preserve the proved originals in order"
        ):
            self.freeze_with_pool(pool)

        release["view_ids"] = [3, 4, 1]
        path = pool / "private/captures.json"
        captures = read_json(path)
        for record in captures["captures"]:
            if record["view"] == 4:
                record["private"] = True
        write_json(path, captures)
        release["pool_captures_sha256"] = sha(path.read_bytes())
        write_json(self.review, witness)
        with self.assertRaisesRegex(ValueError, "eligible captures of this variant"):
            self.freeze_with_pool(pool)
        self.assertFalse(self.export.exists())

    def test_rejects_a_shifted_numbered_reference(self: Self) -> None:
        scene = read_json(self.scene)
        scene["question"] = "Does it fit in Image 2?"
        write_json(self.scene, scene)
        pool = self.prepare_supplementary_pool()
        write_json(
            pool / "private/case-config.json",
            {
                "question_template": {
                    "text": "Does it fit in Image {setup}?",
                    "views": {"setup": 1},
                }
            },
        )

        with self.assertRaisesRegex(ValueError, "preserve the proved question"):
            self.freeze_with_pool(pool)
        self.assertFalse(self.export.exists())

    def test_single_choice_lean_emission_accepts_any_one_declared_option(
        self: Self,
    ) -> None:
        scene = read_json(self.scene)
        scene["geometry"] = {}
        scene["options"].update({"C": "Another outcome", "D": "A fourth outcome"})
        scene["verification"]["source"] = {}
        answers = {"base": "D", "twin": "C"}
        scene["verification"]["archived_answers"] = answers
        with patch("spatial_benchmark.verification.lean.emit.recipe") as registry:
            verifier = registry.return_value
            verifier.multiple_select = False
            verifier.lean_sources = None
            verifier.option_proofs = None
            verifier.proofs.return_value = []
            emit(scene, "scene-digest")
            verifier.proofs.assert_called_once_with({}, answers, {})

            for unsupported in ("E", "CD"):
                answers["base"] = unsupported
                with self.assertRaisesRegex(ValueError, "exactly one supported choice"):
                    emit(scene, "scene-digest")
