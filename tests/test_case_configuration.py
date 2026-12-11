"""Check the common case definition and layout without importing Blender."""

import json
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Self

from spatial_benchmark.dataset.authoring.pipeline import build_text, snapshot_config
from spatial_benchmark.dataset.authoring.registry import CASES, configuration
from spatial_benchmark.dataset.cases.archives import standby_case
from spatial_benchmark.dataset.cases.case_005_service_corridor.layout import PLAN
from spatial_benchmark.dataset.cases.case_005_service_corridor.clearance import (
    check_world,
)
from spatial_benchmark.verification.recipes import RECIPES


class CaseConfigurationTests(unittest.TestCase):
    def test_release_numbering_keeps_standby_out_of_authoring(self: Self) -> None:
        case_root = (
            Path(__file__).resolve().parents[1] / "src/spatial_benchmark/dataset/cases"
        )
        packages = sorted(case_root.glob("case_*/case.py"))
        numbers = [int(path.parent.name.split("_", 2)[1]) for path in packages]
        self.assertEqual(numbers, list(range(1, len(CASES) + 1)))
        self.assertTrue(CASES.keys() <= RECIPES.keys())

        archive_id = "under_sink_drip"
        self.assertNotIn(archive_id, CASES)
        self.assertEqual(standby_case(archive_id).id, archive_id)
        self.assertTrue(
            RECIPES[archive_id]
            .lean_sources.resolve()
            .is_relative_to(case_root / "archives")
        )

    def test_setting_prototype_views_preserves_final_views(self: Self) -> None:
        case = CASES["fit"]
        draft_views = (
            replace(case.source_views[0], name="Draft view", eye=(1, 2, 3)),
            *case.source_views[1:],
        )
        updated = replace(case, prototype_views=draft_views)
        self.assertEqual(updated.views("prototype"), draft_views)
        self.assertEqual(updated.views("realistic"), case.source_views)
        self.assertEqual(updated.private_views, case.private_views)

    def test_frozen_workbench_geometry_is_shared_by_stages(self: Self) -> None:
        record = json.loads(json.dumps(configuration("fit")))
        self.assertEqual(record["geometry"]["base"]["usable_depth"], 1.26)
        self.assertEqual(record["geometry"]["twin"]["usable_depth"], 0.34)
        self.assertEqual(record["stages"]["prototype"]["samples"], 8)
        self.assertEqual(record["stages"]["realistic"]["samples"], 16)
        self.assertTrue(record["stages"]["dressed"]["background_clutter"])
        self.assertEqual(record["proof"]["status"], "unverified")

    def test_entryway_camera_pool_keeps_held_out_view_separate(self: Self) -> None:
        record = configuration("entryway_mirror")
        stage = record["stages"]["realistic"]
        self.assertEqual(len(stage["views"]), 5)
        self.assertEqual(stage["views"][-1]["name"], "05-bench-side")
        self.assertIn("1.56 m above the tiled floor", record["question"])
        self.assertNotIn(stage["held_out_view"], stage["views"])
        self.assertEqual(record["geometry"]["observer"], stage["held_out_view"]["eye"])

    def test_cart_case_has_twelve_candidate_views_per_variant(self: Self) -> None:
        case = CASES["service_corridor"]
        plan = tuple(case.captures("prototype"))
        self.assertEqual(len(plan), 26)
        self.assertEqual([item.view.id for item in plan[:12]], list(range(1, 13)))
        self.assertFalse(any(item.private for item in plan[:12]))
        self.assertTrue(plan[12].private)
        self.assertEqual(
            plan[12].relative_path.as_posix(), "private/base-cart-audit.png"
        )
        snapshot = snapshot_config(case)["stages"]["prototype"]
        self.assertEqual([view["id"] for view in snapshot["views"]], list(range(1, 13)))
        self.assertEqual(snapshot["held_out_view"]["id"], 13)

    def test_door_layout_updates_partition_boxes_in_the_snapshot(self: Self) -> None:
        partition = next(
            wall for wall in PLAN.partitions if wall.id == "copy-clearance"
        )
        self.assertIsNotNone(partition.opening)
        opening = replace(partition.opening, jamb_centres=(-3.63, -2.73))
        revised = replace(partition, opening=opening)
        layout = replace(
            PLAN,
            partitions=tuple(
                revised if wall.id == partition.id else wall for wall in PLAN.partitions
            ),
        )
        original = CASES["service_corridor"]

        def changed_geometry() -> dict[str, object]:
            return original.layout() | layout.geometry()

        case = replace(original, layout=changed_geometry)
        geometry = snapshot_config(case)["geometry"]
        lintel = next(
            box for box in geometry["boxes"] if box["id"] == "copy-clearance-lintel"
        )
        self.assertAlmostEqual(lintel["size"][0], 0.9)
        self.assertEqual(lintel["size"], revised.boxes()[2].size)
        with TemporaryDirectory() as temporary:
            base, updated = (Path(temporary) / folder for folder in ("base", "updated"))
            build_text(CASES["service_corridor"], base)
            build_text(case, updated)
            self.assertNotEqual(
                (base / "text-prototype.png").read_bytes(),
                (updated / "text-prototype.png").read_bytes(),
            )

    def test_cart_badge_swap_changes_only_the_kitchen_verdicts(self: Self) -> None:
        layout = CASES["service_corridor"].layout()
        result = check_world(layout, False)
        self.assertEqual(result["base"]["answer"], "ABD")
        self.assertEqual(result["twin"]["answer"], "BCD")
        base = result["base"]["journeys"]
        self.assertEqual(
            base["yellow"]["routes"]["kitchen"]["gates"]["kitchen-clearance"], 480
        )
        self.assertEqual(base["blue"]["routes"]["copy"]["gates"]["copy-clearance"], 860)
        self.assertFalse(base["blue"]["routes"]["kitchen"]["passes"])
        self.assertGreater(base["blue"]["routes"]["copy"]["minimum_sweep_gap_mm"], 0)
        dressed = check_world(layout, True)
        self.assertEqual(dressed["base"]["answer"], result["base"]["answer"])
        self.assertEqual(dressed["twin"]["answer"], result["twin"]["answer"])

    def test_rejects_source_and_private_id_collision(self: Self) -> None:
        case = CASES["service_corridor"]
        bad = replace(case, private_views=(replace(case.private_views[0], id=1),))
        with self.assertRaisesRegex(ValueError, "distinct positive view IDs"):
            tuple(bad.captures("prototype"))


if __name__ == "__main__":
    unittest.main()
