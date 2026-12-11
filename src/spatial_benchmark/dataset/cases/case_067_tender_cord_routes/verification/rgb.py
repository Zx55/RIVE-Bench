"""Read the visible paired leads and signed post crossings from actual captures."""

from math import cos, hypot, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.cases.case_067_tender_cord_routes.geometry import Record


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        return np.array(im.convert("RGB"), dtype=np.int16)


def mod_scale(value: Record | list, factor: float, field: str = "") -> Record | list:
    if isinstance(value, dict):
        return {
            k: mod_scale(v, factor, k) if isinstance(v, (dict, list)) else v
            for k, v in value.items()
        }
    if (
        field.endswith("_xyz")
        and len(value) == 2
        and all(type(x) in (int, float) for x in value)
    ):
        return [factor * x for x in value]
    return [
        mod_scale(v, factor, field) if isinstance(v, (dict, list)) else v for v in value
    ]


def crop(im: np.ndarray, x: float, y: float, offx: float, offy: float) -> np.ndarray:
    return im[
        round(y - offy) : round(y + offy) + 1, round(x - offx) : round(x + offx) + 1
    ]


def braid(im: np.ndarray, xy: tuple[float, float], half_width: float) -> float:
    r = crop(im, *xy, half_width, half_width).reshape(-1, 3)
    # The surveyed braid is an ochre textile against a dark low-chroma deck.
    marker = np.maximum(0, r[:, 0] - r[:, 2])
    return float(np.quantile(marker, 0.8))


def bows(im: np.ndarray, record: Record, resized: bool, pitch: float) -> Record:
    data = {}
    for name, info in record["bow_reads"].items():
        cx, cy = record["posts_xyz"][0 if name[0] == "L" else 1]
        _, tip = info["arc_probe_xyz"]
        radius = cy - tip
        inner = 1.0 if resized else 1.7
        cut = [
            braid(
                im,
                (cx + radius * cos(radians(deg)), cy - radius * sin(radians(deg))),
                inner,
            )
            for deg in (0, 36, 67, 90, 118, 149, 186, 218, 320)
        ]
        m1, m2 = (
            record["tags"][str(info[k])]["mouth_xyz"][1]
            for k in ("first_mouth", "other_mouth")
        )
        short = braid(im, (cx, (m1 + m2) / 2 - 0.029 * pitch), inner)
        crossed = min(cut) > 26
        if not crossed and (max(cut) > 22 or short < 27):
            raise ValueError(
                f"We cannot distinguish a full {name} turn from its direct bypass."
            )
        data[name] = {
            "first_mouth": info["first_mouth"],
            "other_mouth": info["other_mouth"],
            "crosses_north_cut": crossed,
            "bow_sample_contrasts": cut,
            "bypass_contrast": short,
        }
    return data


def lead_sample(im: np.ndarray, point: list[float], half_width: float) -> np.ndarray:
    region = crop(im, *point, half_width, 2.4 if half_width < 1 else 3.7)
    if not region.size:
        raise ValueError("A colored physical return witness is outside the frame.")
    flat = region.reshape(-1, 3)
    chroma = flat.max(axis=1) - flat.min(axis=1)
    choice = flat[chroma >= np.quantile(chroma, 0.63)]
    raw = np.median(choice, axis=0)
    if float(raw.max() - raw.min()) < 14:
        raise ValueError(f"The visible lead has no resolvable colored sleeve: {raw}.")
    return raw


def normalized(value: np.ndarray) -> np.ndarray:
    return 255 * value / max(1, float(value.sum()))


def returns(im: np.ndarray, tray: Record, resized: bool, pitch: float) -> Record:
    stamps = {}
    pos = {}
    for stage in tray["stages"]:
        if "conn" not in stage:
            continue
        for end, xy in zip(stage["conn"], stage["leads_xyz"], strict=True):
            stamps[end] = lead_sample(im, xy, 0.72 if resized else 1.65)
            pos[end] = xy
    if sorted(stamps) != list(range(10)):
        raise ValueError("The end guides and eight return ports are not all measured.")
    mates = {}
    clear = {}
    for e, value in stamps.items():
        rank = sorted(
            (float(np.linalg.norm(normalized(value) - normalized(other))), j)
            for j, other in stamps.items()
            if j != e
        )
        a, b = rank[:2]
        if a[0] > 12 or b[0] - a[0] < 6:
            raise ValueError(f"Ambiguous visible dyed return identity at {e}: {rank}.")
        mates[e] = a[1]
        clear[str(e)] = round(b[0] - a[0], 4)
    if any(mates[mates[key]] != key for key in mates):
        raise ValueError(
            "The actual dyed connectors do not form a two-ended correspondence."
        )
    a, b = tray["plan_guides_xyz"]
    y = (a[1] + b[1]) / 2
    # The bright straight line is physically floor paint observed between the two guide arms.
    dash = crop(
        im, (a[0] + b[0]) / 2, y, 0.11 * pitch, 1.2 if resized else 1.9
    ).reshape(-1, 3)
    exposed = float(np.quantile(dash.mean(axis=1), 0.82))
    if (
        abs(a[1] - b[1]) > 0.15
        or exposed < 140
        or hypot(a[0] - b[0], a[1] - b[1]) < 0.50 * pitch
    ):
        raise ValueError("The guide-to-guide straight reference is not visibly empty.")
    return {
        "matches": [mates[x] for x in range(10)],
        "lead_rgb": {str(k): list(map(float, stamps[k])) for k in range(10)},
        "identity_guards": clear,
        "clear_reference_luma": round(exposed, 3),
        "guide_pixels": [a, b],
        "lead_pixels": {str(k): pos[k] for k in range(10)},
    }


def read_packet(
    files: dict[int, Path], findings: dict[int, Record], resized: bool = False
) -> Record:
    result = {}
    for role, file in sorted(files.items()):
        im = rgb(file)
        meta = findings[role]
        scale = im.shape[1] / meta["size_px"][0]
        tray = meta["witness_pixels"]
        if resized:
            tray = mod_scale(tray, scale)
        pitch = im.shape[1] / meta["ortho_scale"]
        observations = {}
        for name, t in tray.items():
            if role in (1, 2):
                observations[name] = bows(im, t, resized, pitch)
            else:
                observations[name] = returns(im, t, resized, pitch)
        result[str(role)] = observations
    return result
