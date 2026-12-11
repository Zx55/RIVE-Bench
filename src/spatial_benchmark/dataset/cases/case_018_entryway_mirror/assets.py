"""Surface finishes and furnishings referenced from the shared asset store."""

from math import pi

from spatial_benchmark.assets.specs import ModelPlacement, SurfaceFinish

SURFACES = (
    SurfaceFinish("wall", "white_plaster_02", 1.8, 0.34),
    SurfaceFinish("floor", "concrete_floor_02", 1.8, 0.46),
)
BENCH_PLANT = ModelPlacement(
    "potted_plant_01", (1.57, 4.03), (0.60, 0.48, 0.86), pi / 3
)
LANDING_TABLE = ModelPlacement("WoodenTable_03", (-1.76, -0.56), (1.34, 0.54, 0.91), pi)
