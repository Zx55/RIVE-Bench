"""Read cured color, matching registration, opaque outlines and full spot ink from RGB."""

from dataclasses import dataclass
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, binary_fill_holes, label

from spatial_benchmark.dataset.cases.case_059_overspray_order.geometry import (
    COLORS,
    Record,
)

Array = np.ndarray
S = 1000


def pixels(path: Path) -> Array:
    with Image.open(path) as image:
        if image.mode != "RGB":
            raise ValueError("A native source must remain three-channel RGB.")
        return np.asarray(image).astype(np.int16)


def norm(x: Array) -> float:
    return float(np.linalg.norm(x))


def unit(x: Array) -> Array:
    return x / norm(x)


def sample(rgb: Array, p: Array) -> Array:
    xy = np.floor(p).astype(int)
    return rgb[xy[..., 1], xy[..., 0]]


def patch(rgb: Array, pos: Array, radius: int) -> tuple[Array, Array]:
    x, y = np.floor(pos).astype(int)
    yy, xx = np.mgrid[y - radius : y + radius + 1, x - radius : x + radius + 1]
    return np.stack((xx + 0.5, yy + 0.5), axis=-1), rgb[yy, xx]


def bracket(value: float, amount: float) -> list[int]:
    return [floor((value - amount) * S), ceil((value + amount) * S)]


def hue_blue(values: Array) -> Array:
    return (values[..., 2] - values[..., 0] > 33) & (
        values[..., 2] - values[..., 1] > 11
    )


def section(rgb: Array, row: Record) -> Record:
    corners = np.asarray(row["outline_xyz"])
    origin = np.asarray(row["center_xyz"])
    u = unit(corners[1] - corners[0])
    v = unit(corners[0] - corners[-1])
    a, b = np.asarray(row["window_xyz"])
    n = float((b - a) @ u) / 2
    m = float((b - a) @ v) / 2
    interior = origin + np.array(
        [
            ui * u * n + vi * v * m
            for ui in np.linspace(-0.90, 0.90, 15)
            for vi in np.linspace(-0.90, 0.90, 15)
        ]
    )
    tone = sample(rgb, interior)
    exposed = float(hue_blue(tone).mean())
    reference = sample(
        rgb,
        np.array(row["reference_xyz"])
        + np.array([[0, 0], [2, 0], [-2, 0], [0, 2], [0, -2]]),
    )
    if float(hue_blue(reference).mean()) > 0:
        raise ValueError("A protected reference outside a spray aperture carries blue.")
    for q in row["bores_xyz"]:
        dark = sample(rgb, np.array(q) + np.array([[0, 0], [1, 0], [-1, 0]])).mean()
        if dark >= 190:
            raise ValueError("A matching alignment bore is washed out.")
    return {
        "aperture_center_px": origin.tolist(),
        "aperture_size_px": [2 * n, 2 * m],
        "reference_px": row["reference_xyz"],
        "bores_px": row["bores_xyz"],
        "reference_rgb": np.median(reference, axis=0).tolist(),
        "blue_coverage": exposed,
    }


def pigment_edges(rgb: Array, row: Record) -> list[float]:
    outline = np.asarray(row["outline_xyz"])
    center = np.asarray(row["center_xyz"])
    x, y = unit(outline[1] - outline[0]), unit(outline[0] - outline[-1])
    diag = np.asarray(row["window_xyz"][1]) - np.asarray(row["window_xyz"][0])
    sizes = []
    for axis in (x, y):
        half = float(diag @ axis) / 2
        ends = []
        for sign in (-1, 1):
            pen = np.arange(-9, 9, 0.25)
            tone = sample(rgb, center + sign * (half + pen[:, None]) * axis)
            active = np.flatnonzero(hue_blue(tone))
            if len(active) < 10 or active[-1] == len(pen) - 1:
                raise ValueError(
                    "One cured pigment boundary is missing in the actual window."
                )
            j = active[-1]
            ends.append(half + float((pen[j] + pen[j + 1]) / 2))
        sizes.append(sum(ends))
    return sizes


def aperture(rgb: Array, collar: Record, sample_mark: Record) -> Record:
    center = np.asarray(collar["center_xyz"])
    pos = np.asarray(collar["outline_xyz"])
    u = unit(pos[1] - pos[0])
    v = unit(pos[0] - pos[-1])
    diagonal = np.asarray(collar["window_xyz"][1]) - np.asarray(collar["window_xyz"][0])
    half = (float(diagonal @ u) / 2, float(diagonal @ v) / 2)
    observed = []
    for axis, extent in zip((u, v), half, strict=True):
        seen = []
        for sign in (-1, 1):
            offsets = np.arange(-8, 8, 0.35)
            ray = center + sign * (extent + offsets[:, None]) * axis
            gray = sample(rgb, ray).mean(axis=1)
            inside, outside = float(np.median(gray[:7])), float(np.median(gray[-7:]))
            if inside - outside < 13:
                raise ValueError(
                    "The real open collar fails foreground/background contrast."
                )
            mask = np.flatnonzero(gray > (inside + outside) / 2)
            end = mask[-1]
            if end >= len(offsets) - 1:
                raise ValueError("The opaque collar loses one of its aperture edges.")
            seen.append(extent + float((offsets[end] + offsets[end + 1]) / 2))
        observed.append(sum(seen))
    if any(
        abs(a - b) > 3.8
        for a, b in zip(observed, sample_mark["aperture_size_px"], strict=True)
    ):
        raise ValueError(
            "The cutout and cured window have visibly different dimensions."
        )
    return {
        "center_px": center.tolist(),
        "observed_open_size_px": observed,
        "bores_px": collar["bores_xyz"],
    }


def paint_section(rgb: Array, data: Record, name: str) -> Record:
    pair = {k: section(rgb, data[k]) for k in ("print", name)}
    f, g = pair["print"]["blue_coverage"], pair[name]["blue_coverage"]
    if not (f > 0.975 and g < 0.025 or g > 0.975 and f < 0.025):
        raise ValueError("The visual witness does not show exactly one first-hit face.")
    owner = name if g > f else "print"
    actual = pigment_edges(rgb, data[owner])
    window = aperture(rgb, data["collar"], pair[owner])
    if any(
        abs(a - b) > 3.4
        for a, b in zip(actual, window["observed_open_size_px"], strict=True)
    ):
        raise ValueError("Cured paint footprint differs from the actual open collar.")
    return {
        "cover": name,
        "upper": g > f,
        "painted_pair": pair,
        "pigment_edge_size_px": actual,
        "collar": window,
    }


def target_pin(rgb: Array, about: Array, square: bool) -> Array:
    scale = min(rgb.shape[1] / 1810, 1.0)
    xy, val = patch(rgb, about, ceil((8 if square else 11) * scale))
    if square:
        selected = val.mean(axis=2) < 94
    else:
        selected = (val[..., 0] - val[..., 2] > 27) & (val[..., 1] - val[..., 2] > 12)
    selected &= np.linalg.norm(xy - about, axis=2) < scale * (7.5 if square else 10.6)
    pts = xy[selected]
    if len(pts) < max(5, ceil(9 * scale * scale)):
        raise ValueError(f"A frame pin is missing around {about}.")
    center = (pts.min(axis=0) + pts.max(axis=0)) / 2
    if norm(center - about) > 3.7:
        raise ValueError("A frame landmark falls outside its local crop.")
    return center


@dataclass(frozen=True)
class Frame:
    origin: Array
    basis: Array
    scale: float
    notes: Record

    def at(self, p: Array) -> Array:
        return (p - self.origin) @ np.linalg.inv(self.basis)


def frame(rgb: Array, chart: Record) -> Frame:
    fid = np.asarray(
        [
            target_pin(rgb, np.asarray(p), i == 3)
            for i, p in enumerate(chart["keys_xyz"])
        ]
    )
    X = np.column_stack((np.ones(4), np.asarray(chart["grid_indices"])))
    matrix = np.linalg.lstsq(X, fid, rcond=None)[0]
    res = float(np.max(np.linalg.norm(X @ matrix - fid, axis=1)))
    basis = matrix[1:, :]
    scale = float(np.mean(np.linalg.norm(basis, axis=1)))
    if (
        res > 1.9
        or np.linalg.det(basis) >= 0
        or abs(float(unit(basis[0]) @ unit(basis[1]))) > 0.006
    ):
        raise ValueError(
            "A registered grid does not admit a consistent upright metric frame."
        )
    return Frame(
        matrix[0],
        basis,
        scale,
        {
            "pins_px": fid.tolist(),
            "basis_px": basis.tolist(),
            "scale_px_per_square": scale,
            "residual_px": res,
        },
    )


def line_edge(rgb: Array, x: Array, y: Array, center: Array) -> list[Array]:
    u = unit(y - x)
    n = np.array([-u[1], u[0]])
    if (x - center) @ n < 0:
        n = -n
    points = []
    tilt = np.arange(-8, 9, 0.30)
    for f in (0.21, 0.29, 0.37, 0.46, 0.53, 0.62, 0.70, 0.79):
        start = x + f * (y - x)
        pix = sample(rgb, start + tilt[:, None] * n)
        inside, outside = np.median(pix[:7], axis=0), np.median(pix[-7:], axis=0)
        if norm(inside - outside) < 15:
            continue
        own = np.linalg.norm(pix - inside, axis=-1) < np.linalg.norm(
            pix - outside, axis=-1
        )
        valid = np.flatnonzero(own)
        if len(valid) and valid[-1] < len(tilt) - 1:
            end = valid[-1]
            points.append(start + float((tilt[end] + tilt[end + 1]) / 2) * n)
    if len(points) < 4:
        raise ValueError(f"Too little outline contrast near {x.tolist()}–{y.tolist()}.")
    return points


def cover(rgb: Array, node: Record, name: str, allowance: int) -> Record:
    c = frame(rgb, node)
    points = np.asarray(node["rects_xyz"][0])
    center = points.mean(axis=0)
    side = []
    detected = []
    for i, k in enumerate((1, 0, 1, 0)):
        w = line_edge(rgb, points[i], points[(i + 1) % 4], center)
        detected.append(np.asarray(w).tolist())
        side.append(float(np.median(c.at(np.asarray(w))[:, k])))
    main = [side[3], side[0], side[1], side[2]]
    amt = 0.048 + allowance / c.scale
    main_bounds = [bracket(k, amt) for k in main]

    # For the ears and neck, the complete visible color extension is enough
    # to bound all of its possible coordinates. There is no need to measure
    # interface edges already covered by the main rectangular plate.
    aux = np.asarray(node["rects_xyz"][1:]).reshape(-1, 2)
    low, high = (
        np.floor(aux.min(axis=0)).astype(int) - 6,
        np.ceil(aux.max(axis=0)).astype(int) + 6,
    )
    yy, xx = np.mgrid[low[1] : high[1] + 1, low[0] : high[0] + 1]
    xy = np.stack((xx + 0.5, yy + 0.5), axis=-1)
    colors = rgb[yy, xx]
    original = np.median(
        sample(rgb, center + np.array([[-3, -3], [4, -2], [2, 5], [-4, 2]])), axis=0
    )
    chosen = np.linalg.norm(colors - original, axis=2) < 30
    shape = c.at(xy)
    if name == "green":
        chosen &= shape[..., 0] <= main[0] + 0.015
    elif name == "amber":
        chosen &= shape[..., 0] >= main[2] - 0.015
    else:
        chosen &= shape[..., 1] <= main[1] + 0.015
    extent = shape[chosen]
    if len(extent) < 80:
        raise ValueError(f"Cannot measure {name}'s connected opaque ear and neck.")
    minima = extent.min(axis=0) - amt - 0.045
    maxima = extent.max(axis=0) + amt + 0.045
    aux_x = [floor(S * minima[0]), ceil(S * maxima[0])]
    aux_y = [floor(S * minima[1]), ceil(S * maxima[1])]
    return {
        "frame": c.notes,
        "main_measured_grid": main,
        "digitized_edges_px": detected,
        "aux_visible_support": [minima.tolist(), maxima.tolist()],
        "rects_bands": [main_bounds, *[[aux_x, aux_y, aux_x, aux_y] for _ in range(2)]],
    }


def medallion(rgb: Array, obj: Record, c: Frame, allowance: int) -> Record:
    point = np.array(obj["center_xyz"])
    preferred = norm(np.array(obj["radius_witness_xyz"]) - point)
    xy, val = patch(rgb, point, ceil(preferred + 12))
    r = np.linalg.norm(xy - point, axis=-1)
    color = np.median(val[(r > 0.34 * preferred) & (r < 0.68 * preferred)], axis=0)
    mask = np.linalg.norm(val - color, axis=-1) < 26
    ids, _ = label(mask)
    allowed = (r < 0.65 * preferred) & (ids > 0)
    ident = int(np.argmax(np.bincount(ids[allowed])))
    region = binary_fill_holes(ids == ident)
    if ident == 0:
        raise ValueError("A medallion lost its full material boundary.")
    boundary = xy[region & ~binary_erosion(region)]
    d = boundary - point
    mat = np.column_stack((2 * d[:, 0], 2 * d[:, 1], np.ones(len(d))))
    fitted = np.linalg.lstsq(mat, (d**2).sum(axis=1), rcond=None)[0]
    mid = point + fitted[:2]
    measured = np.linalg.norm(boundary - mid, axis=1)
    radius = (float(np.median(measured)) + 0.3) / c.scale
    if np.ptp(measured) > 4.5 or abs(radius * c.scale - preferred) > 4:
        raise ValueError("The complete fringe of a circular print is unclear.")
    actual = c.at(mid)
    return {
        "center_px": mid.tolist(),
        "center_grid": actual.tolist(),
        "radius_grid": radius,
        "circle_bounds": [
            *(bracket(n, 0.046 + allowance / c.scale) for n in actual),
            bracket(radius, 0.025 + allowance / c.scale),
        ],
    }


def read_role(path: Path, row: Record, allowance: int) -> Record:
    rgb = pixels(path)
    role = row["role"]
    data = row["witness_pixels"]
    if role < 4:
        return paint_section(rgb, data["local_members"], COLORS[role - 1])
    if role == 4:
        return {k: cover(rgb, v, k, allowance) for k, v in data["covers"].items()}
    chart = frame(rgb, data | {"grid_indices": row["grid_indices"]})
    return {
        "frame": chart.notes,
        "discs": {
            k: medallion(rgb, v, chart, allowance)
            for k, v in data["medallions"].items()
        },
    }


def read_packet(
    paths: dict[int, Path], rows: dict[int, Record], allowance: int
) -> Record:
    return {str(i): read_role(paths[i], rows[i], allowance) for i in range(1, 6)}
