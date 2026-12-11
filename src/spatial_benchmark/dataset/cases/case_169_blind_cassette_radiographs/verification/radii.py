"""Read conservative ball and bore radius bounds from the registered films."""

from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import original_images

FEATURE_WINDOW = 3


def disk_radius_upper(
    image: Image.Image, marker: list[float], pitch: float, *, bright: bool
) -> float:
    x, y = map(round, marker)
    inner_sample = round(0.23 * pitch)
    exterior_sample = round(0.86 * pitch)
    edge_positions = []
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):

        def blue(distance: int) -> int:
            return image.getpixel((x + dx * distance, y + dy * distance))[2]

        inner, outside = blue(inner_sample), blue(exterior_sample)
        if (inner - outside if bright else outside - inner) < 35:
            raise ValueError("The calibrated circular feature edge is not distinct.")
        midpoint = (inner + outside) / 2
        profile = [
            i
            for i in range(inner_sample, exterior_sample)
            if (blue(i) > midpoint if bright else blue(i) < midpoint)
        ]
        edge_positions.append(max(profile))
    return (max(edge_positions) + FEATURE_WINDOW) / pitch


def radius_bounds(root: Path, variant: str, evidence: Record) -> Record:
    frames = {frame["view"]: frame for frame in original_images(root)[variant]}
    marker_rows = evidence["visual"]
    profiles = (
        (1, 8, 10, ("xy1", "xy2", "xy3"), True),
        (2, 8, 8, ("xz1", "xz2", "xz3"), True),
        (3, 10, 8, ("yz1", "yz2", "yz3"), True),
        (5, 10, 8, ("a", "b", "c", "d"), False),
    )
    maximum = {True: 0.0, False: 0.0}
    details = {}
    for view, x_units, y_units, names, bright in profiles:
        row = marker_rows[str(view)]
        markers = row["markers"]
        pitch = min(
            (abs(markers["x1b"][0][0] - markers["x1a"][0][0]) - 2 * FEATURE_WINDOW)
            / x_units,
            (abs(markers["y1b"][0][1] - markers["y1a"][0][1]) - 2 * FEATURE_WINDOW)
            / y_units,
        )
        with Image.open(root / frames[view]["path"]) as opened:
            image = opened.convert("RGB")
            measured = {
                name: disk_radius_upper(image, markers[name][0], pitch, bright=bright)
                for name in names
            }
        maximum[bright] = max(maximum[bright], *measured.values())
        details[str(view)] = {
            "sha256": row["sha256"],
            "pitch_lower_px": pitch,
            "radius_upper": measured,
        }
    upper = maximum[True] + maximum[False]
    if not 0 < upper < 1.5:
        raise ValueError(
            f"The original images do not support the contact radius: {upper}."
        )
    return {"upper": upper, "views": details}
