"""Read the independent dry-site survey and level cues from actual solver RGB."""

from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record


def crop(image: np.ndarray, point: list[float], radius: int) -> np.ndarray:
    x, y = (round(i) for i in point)
    return image[y - radius : y + radius + 1, x - radius : x + radius + 1]


def rgb(image: np.ndarray, p: list[float], radius: int) -> np.ndarray:
    return np.median(crop(image, p, radius).reshape((-1, 3)), axis=0)


def connection(a: np.ndarray, readout: Record, scale: float) -> Record:
    left, right = readout["test_paths"]
    r = max(2, round(5 * scale))
    tones = [rgb(a, p, r) for p in (left, right)]
    signatures = [float(v[0] - v[1]) for v in tones]
    selected = [k for k, v in zip(("J", "B"), signatures, strict=True) if v > 24]
    if len(selected) != 1 or min(signatures) > -11:
        raise ValueError(f"No single visible selected upstream pipe: {signatures}")
    target = left if selected[0] == "J" else right
    middle = (left[0] + right[0]) / 2
    checks = [
        rgb(a, [x, target[1]], r)
        for x in np.linspace(
            max(min(middle, target[0]), 0) + 13, max(middle, target[0]) - 13, 21
        )
    ]
    metal = min(float(v[0] - v[1]) for v in checks)
    if metal < 20:
        raise ValueError("The feed metal path is incomplete.")
    cap_point = readout["physical_couplings"][int(selected[0] == "J")]
    cap = rgb(a, cap_point, r)
    if cap[0] - cap[2] < 66:
        raise ValueError("No positive sealed spare intake witness.")
    return {
        "feed": selected[0],
        "body_delta": signatures,
        "continuous_pipe_guard": metal,
        "spare_cap_copper_contrast": float(cap[0] - cap[2]),
    }


def thin_mark(
    channels: np.ndarray, observed: list[float], window: int, half_width: int, dye: bool
) -> tuple[float, float]:
    x, y = (round(q) for q in observed)
    strip = channels[y - window : y + window + 1, x - half_width : x + half_width + 1]
    if dye:
        score = np.quantile((strip[:, :, 0] - strip[:, :, 2]), 0.68, axis=1)
        q = int(np.argmax(score))
        if score[q] < 65:
            raise ValueError(
                f"Elevation pointer near {(x, y)} has low color contrast: {score.tolist()}"
            )
    else:
        score = np.mean(strip, axis=(1, 2))
        q = int(np.argmax(score))
        if score[q] < 103:
            raise ValueError(
                f"No light staff graduation near {(x, y)}: {score.tolist()}"
            )
    first = max(0, q - 1)
    last = min(len(score), q + 2)
    core = score[first:last].copy()
    core = np.maximum(0, core - min(score))
    pos = (
        float(np.average(np.arange(first, last), weights=core))
        if sum(core) > 0
        else float(q)
    )
    return y - window + pos, float(score[q])


def staff(
    a: np.ndarray, schema: Record, scale: float, reservoir: bool = False
) -> Record:
    p = schema["ruler"]
    rad = max(1, round(2 * scale))
    half = max(2, round((10 if reservoir else 5) * scale))
    refs = [thin_mark(a, v, rad, half, False) for v in p[1:]]
    y = [p[0] for p in refs]
    step, zero = np.polyfit([40, 80, 120], y, 1)
    if step >= 0 or max(abs(np.polyval([step, zero], [40, 80, 120]) - y)) > 0.85:
        raise ValueError(
            f"Graduations do not share the same linear elevation axis: {y}"
        )
    if reservoir:
        bounds = schema["water_sample_line"]
        x0, x1 = sorted(round(x) for x, _ in bounds)
        pos = schema["liquid"][1]
        span = max(4, round(9 * scale))
        j = round(pos) - span
        chunk = a[j : j + 2 * span + 1, x0:x1]
        top = chunk.mean(axis=(1, 2))
        threshold = float(max(top) - min(top))
        if threshold < 47:
            raise ValueError("The actual inside waterline has low contrast.")
        row = float(j + int(np.argmax(top)))
        marker = float(max(top))
    else:
        row, marker = thin_mark(
            a, schema["lip"], max(2, round(4 * scale)), max(2, round(5 * scale)), True
        )
    result = (row - zero) / step
    return {
        "measured_cm": round(float(result), 5),
        "ruler_rows_px": [round(v, 5) for v in y],
        "zero_px": round(float(zero), 5),
        "level_row_px": round(row, 5),
        "min_tick_luma": round(min(v for _, v in refs), 4),
        "marker_contrast": round(marker, 4),
    }


def gallery(a: np.ndarray, structure: Record, scale: float) -> Record:
    seat_points = structure["seat_centers"]
    radius = max(2, round(scale * 4))
    caps = [rgb(a, v, radius) for v in seat_points]
    contrast = [float(c[0] - c[1]) for c in caps]
    capped = [k for k, v in zip(("K", "L", "R"), contrast, strict=True) if v > 22]
    if capped not in (["K"], ["R"]) or min(contrast) > -15:
        raise ValueError(f"No uniquely plugged spare gallery end: {contrast}")
    chosen = "K" if capped[0] == "R" else "R"
    end = 0 if chosen == "K" else 2
    mid_points = structure["loop_centers"]
    ref, dst = mid_points[1], mid_points[end]
    sections = [rgb(a, [x, ref[1]], radius) for x in np.linspace(ref[0], dst[0], 41)]
    for k in (1, end):
        c, p = mid_points[k], seat_points[k]
        sections += [
            rgb(a, [c[0], y], radius) for y in np.linspace(c[1], p[1] - 10, 23)
        ]
    continuous = min(float(v[1] - v[0]) for v in sections)
    unused = rgb(a, mid_points[2 if end == 0 else 0], radius)
    if continuous < 13 or unused[1] - unused[0] > 12:
        raise ValueError(
            f"The U path does not lie continuously in the open cassette: {continuous}"
        )
    return {
        "seat": chosen,
        "sealed": capped[0],
        "cap_guard": max(contrast),
        "continuous_floor_guard": continuous,
        "n_samples": len(sections),
    }


def read(role: int, p: Path, datum: Record, width: int | None = None) -> Record:
    with Image.open(p) as src:
        im = src.convert("RGB")
    scale = 1
    if width:
        scale = width / im.width
        im = im.resize((width, round(im.height * scale)), Image.Resampling.LANCZOS)
    a = np.asarray(im, dtype=float)

    def scaled(item: list | dict) -> list | dict:
        if isinstance(item, dict):
            return {k: scaled(v) for k, v in item.items()}
        return [i * scale if isinstance(i, int | float) else scaled(i) for i in item]

    physical = scaled(datum)
    if role == 1:
        return connection(a, physical, scale)
    if role in (2, 3):
        return {
            n: staff(a, v, scale) for n, v in physical.items() if n != "board_labels"
        }
    if role == 4:
        return staff(a, physical, scale, True)
    if role == 5:
        return gallery(a, physical, scale)
    return {}
