"""Question, camera pool, and build hooks for the service-corridor candidate."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    PoolAudit,
    PoolReview,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.case_005_service_corridor.layout import geometry

from .profile import PROFILE


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_005_service_corridor.render import (
        build_scene as build_office,
    )

    return build_office(layout, request, preset)


def draw_text(case: CaseDefinition, layout: Record, output: Path) -> None:
    from spatial_benchmark.dataset.cases.case_005_service_corridor.prototype.diagram import (
        draw_case,
    )

    draw_case(case, layout, output)


def review_pool(case: CaseDefinition, review: PoolReview) -> PoolAudit:
    from spatial_benchmark.dataset.cases.case_005_service_corridor.review import audit

    return audit(review)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="service_corridor",
    title="Two Carts to the Freight Lift",
    question=(
        "Which carts can reach the freight lift from the stockroom by the listed "
        "routes? Move one cart at a time, upright, without moving other objects. "
        "The outer wheel edges give its full width, and both parked carts are "
        "entirely between the parking strips. Keep its long side aligned with "
        "travel in doorways and narrow passages. It may turn in open areas. Select "
        "all that apply. One or more may be correct."
    ),
    options={
        "A": "The yellow-badge cart can reach the freight lift through the kitchenette.",
        "B": "The yellow-badge cart can reach the freight lift through the copy room.",
        "C": "The blue-badge cart can reach the freight lift through the kitchenette.",
        "D": "The blue-badge cart can reach the freight lift through the copy room.",
    },
    layout=geometry,
    query="paired_cart_route_clearance",
    source_views=(
        View(1, "Badge faces and both handles", (0, -2.35, 1.08), (0, -4.55, 1.49), 30),
        View(2, "Cart rear footprints", (0, -7.35, 0.80), (0, -4.80, 0.37), 29),
        View(
            3, "From stockroom to dispatch", (0.01, -3.14, 1.67), (0.0, 0.04, 0.37), 16
        ),
        View(
            4,
            "Copy room transverse doorway",
            (-0.42, 0.79, 2.10),
            (-1.72, 2.43, 0.25),
            13,
        ),
        View(5, "Kitchenette threshold", (1.10, 1.42, 1.50), (1.10, 4.0, 0.58), 23),
        View(6, "Copy room to records", (-3.22, 1.14, 1.24), (-3.18, 4.00, 0.52), 24),
        View(
            7,
            "Freight lift and both approaches",
            (3.42, 7.40, 1.84),
            (0.00, 6.80, 0.70),
            14,
        ),
        View(
            8,
            "Both sides of the west copy turn",
            (-3.83, 3.47, 2.24),
            (-3.03, 2.23, 0.22),
            14,
        ),
        View(
            9,
            "Across the dispatch floor",
            (0.02, -1.02, 2.34),
            (0, -0.20, 0.18),
            12,
        ),
        View(
            10,
            "Across the cart parking bay",
            (-2.31, -5.40, 2.03),
            (0.11, -4.62, 0.12),
            16,
        ),
        View(
            11,
            "West approach into the freight-lift lobby",
            (-1.78, 7.92, 2.28),
            (-2.12, 6.54, 0.17),
            13,
        ),
        View(
            12,
            "Kitchenette approach to the narrow threshold",
            (1.14, 0.83, 2.44),
            (1.10, 2.10, 0.18),
            15,
        ),
    ),
    private_views=(
        View(
            13,
            "Stockroom authoring view",
            (0, -3.07, 1.95),
            (0, -4.93, 0.62),
            22,
            "cart-audit",
        ),
    ),
    presets={
        "prototype": RenderPreset(640, 400, 5, 8),
        "realistic": RenderPreset(1120, 700, 16, 10),
        "dressed": RenderPreset(1120, 700, 16, 10, background_clutter=True),
    },
    hooks=CaseHooks(
        draw_text=draw_text, build_scene=build_scene, review_pool=review_pool
    ),
    supports_extra_clutter=True,
)
