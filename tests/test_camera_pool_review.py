"""Verify the candidate pool uses the rendered capture receipts."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType
from typing import Self
from unittest import TestCase
from unittest.mock import Mock, patch

from spatial_benchmark.dataset.artifacts import sha, write_json
from spatial_benchmark.dataset.authoring.pipeline import render_stage
from spatial_benchmark.dataset.authoring.registry import CASES
from spatial_benchmark.dataset.authoring.review import read_pool
from spatial_benchmark.dataset.authoring.spec import RenderRequest
from spatial_benchmark.dataset.cases.case_005_service_corridor.verification.footprints import (
    checked_polygon,
    within,
)
from spatial_benchmark.verification.evidence.floor_bounds import (
    FloorBounds,
)


class CameraPoolReviewTests(TestCase):
    def test_interrupted_receipt_write_does_not_publish_a_world(self: Self) -> None:
        case = CASES["service_corridor"]
        renderer = ModuleType("spatial_benchmark.dataset.authoring.render")
        renderer.capture_pool = Mock(return_value=({}, {"world": "rendered"}))
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            private = case.pool_path(root, "prototype") / "private"
            private.mkdir(parents=True)
            (private / "captures.tmp").mkdir()

            with patch.dict(sys.modules, {renderer.__name__: renderer}):
                with self.assertRaises(IsADirectoryError):
                    render_stage(case, RenderRequest(root, "prototype"))

            self.assertTrue((private / "case-config.json").is_file())
            self.assertFalse((private / "world.json").exists())

    def test_rejects_changed_original_and_excludes_private_captures(self: Self) -> None:
        case = CASES["service_corridor"]
        with TemporaryDirectory() as temporary:
            output = Path(temporary)
            private = output / "private"
            private.mkdir()
            write_json(private / "world.json", {})
            captures = []
            for capture in case.captures("prototype"):
                path = output / capture.relative_path
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(capture.relative_path.as_posix().encode())
                captures.append(
                    {
                        "variant": capture.variant,
                        "private": capture.private,
                        "view": capture.view.id,
                        "path": capture.relative_path.as_posix(),
                        "sha256": sha(path.read_bytes()),
                    }
                )
            write_json(
                private / "captures.json",
                {"case_id": case.id, "stage": "prototype", "captures": captures},
            )

            originals = read_pool(case, output, "prototype")
            self.assertEqual(
                [entry["view"] for entry in originals["base"]],
                [view.id for view in case.views("prototype")],
            )
            self.assertFalse(
                any("private/" in entry["path"] for entry in originals["twin"])
            )
            with self.assertRaisesRegex(ValueError, "another case or stage"):
                read_pool(case, output, "dressed")

            (output / "twin/04.png").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "differs from its render receipt"):
                read_pool(case, output, "prototype")


class PhotoFootprintTests(TestCase):
    def test_clear_region_accounts_for_calibration_uncertainty(self: Self) -> None:
        grid = [[100 + 80 * x, 100 + 80 * y, x, y] for x in range(3) for y in range(3)]
        polygon = checked_polygon(
            [[120, 120], [220, 120], [220, 220], [120, 220]], (320, 320)
        )
        bounds = FloorBounds.fit(grid, [1.0] * len(grid))

        self.assertTrue(within(bounds, (90, 90, 420, 420), polygon, 300))
        self.assertFalse(within(bounds, (75, 75, 450, 450), polygon, 300))
