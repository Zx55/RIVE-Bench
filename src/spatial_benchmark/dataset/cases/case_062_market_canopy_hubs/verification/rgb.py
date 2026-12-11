"""Measure actual tool shapes, mount keys and polar detents in locked RGB captures."""

from functools import cache
from hashlib import sha256
from math import tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_062_market_canopy_hubs.geometry import (
    DETENTS,
    KEYS,
    ORDER,
)
from spatial_benchmark.dataset.cases.case_062_market_canopy_hubs.layout import WIDTH


def region(
    a: np.ndarray, p: list[float], r: float, y: float | None = None
) -> np.ndarray:
    u, v = p
    y = r if y is None else y
    return a[round(v - y) : round(v + y + 1), round(u - r) : round(u + r + 1)]


def normalized(mask: np.ndarray) -> np.ndarray:
    rows, cols = np.where(mask)
    if len(rows) < 12:
        raise ValueError("A keyed outline or engraved letter is absent.")
    cut = mask[min(rows) : max(rows) + 1, min(cols) : max(cols) + 1]
    drawn = Image.fromarray(np.uint8(cut) * 255)
    return np.asarray(drawn.resize((37, 39), Image.Resampling.LANCZOS)) > 127


def center_component(mask: np.ndarray) -> np.ndarray:
    y, x = (n // 2 for n in mask.shape)
    if not mask[y, x]:
        raise ValueError("The tool mark does not cover its collar center.")
    pending = [(y, x)]
    matched = np.zeros(mask.shape, dtype=bool)
    matched[y, x] = True
    while pending:
        i, j = pending.pop()
        for p, q in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
            if (
                0 <= p < mask.shape[0]
                and 0 <= q < mask.shape[1]
                and mask[p, q]
                and not matched[p, q]
            ):
                matched[p, q] = True
                pending.append((p, q))
    return matched


@cache
def stock_template(symbol: int) -> np.ndarray:
    im = Image.new("L", (64, 64))
    draw = ImageDraw.Draw(im)
    if symbol == 3:
        draw.polygon([(32, 6), (58, 53), (6, 53)], fill=255)
    elif symbol == 4:
        draw.rectangle((8, 24, 56, 40), fill=255)
        draw.rectangle((24, 8, 40, 56), fill=255)
    else:
        draw.polygon([(32, 6), (56, 32), (32, 58), (8, 32)], fill=255)
    return normalized(np.asarray(im) > 127)


@cache
def label_template(label: str, weight: str) -> np.ndarray:
    im = Image.new("L", (96, 96))
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans" + weight + ".ttf", 60
    )
    draw.text((48, 48), label, fill=255, font=font, anchor="mm")
    return normalized(np.asarray(im) > 127)


def best(
    scores: list[tuple[float, str | int]], minimum_gap: float
) -> tuple[str | int, float]:
    ordered = sorted(scores)
    gap = ordered[1][0] - ordered[0][0]
    if ordered[0][0] > 0.27 or gap < minimum_gap:
        raise ValueError(f"No distinct visual identity: {ordered}.")
    return ordered[0][1], round(gap, 6)


def stock(a: np.ndarray, point: list[float], scale: float) -> tuple[int, float, str]:
    raw = region(a, point, 18 * scale)[:, :, :3].mean(axis=2)
    h, w = raw.shape
    yy, xx = np.ogrid[:h, :w]
    inside = (xx - (w - 1) / 2) ** 2 + (yy - (h - 1) / 2) ** 2 <= (19 * scale) ** 2
    low, high = np.percentile(raw[inside], (15, 86))
    if high - low < 48:
        raise ValueError("The dark tool mark has low local contrast.")
    unique = center_component((raw < low + 0.28 * (high - low)) & inside)
    observed = normalized(unique)
    code, margin = best(
        [(float(np.mean(observed != stock_template(x))), x) for x in (3, 4, 5)],
        0.044,
    )
    return int(code), margin, sha256(np.packbits(unique).tobytes()).hexdigest()


def letter(a: np.ndarray, point: list[float], scale: float) -> tuple[str, float]:
    raw = region(a, point, 23 * scale, 23 * scale)[:, :, :3].mean(axis=2)
    low, high = np.percentile(raw, (12, 88))
    if high - low < 55:
        raise ValueError("The ivory letter has low local contrast.")
    observed = normalized(raw > (low + high) / 2)
    code, margin = best(
        [
            (
                min(
                    float(np.mean(observed != label_template(x, w)))
                    for w in ("", "-Bold")
                ),
                x,
            )
            for x in ORDER
        ],
        0.05,
    )
    return str(code), margin


def locator(a: np.ndarray, meta: Record, scale: float) -> tuple[str, Record]:
    s = meta["scale"] * scale
    raw = region(a, meta["center"], 32 * s, 17.5 * s)[:, :, :3].mean(axis=2)
    low, high = np.percentile(raw, (10, 85))
    if high - low < 44:
        raise ValueError("The actual recessed mount has low contrast.")
    dark = raw < (low + high) / 2
    center = np.median(dark[len(dark) // 2 - 1 : len(dark) // 2 + 2, :], axis=0).astype(
        np.int8
    )
    count = int(np.sum(np.diff(np.pad(center, 1)) == 1))
    rows, cols = np.where(dark)
    w, h = int(np.ptp(cols) + 1), int(np.ptp(rows) + 1)
    aspect, extent = w / h, float(dark.sum() / (w * h))
    if count == 2 and aspect > 2.6:
        key = "fork"
    elif count == 1 and aspect > 2.5:
        key = "slot"
    elif count == 1 and 0.72 < extent < 0.88:
        key = "round"
    elif count == 1 and extent > 0.92:
        key = "square"
    else:
        raise ValueError(f"Unclear real recess at {meta}: {(count, aspect, extent)}")
    return key, {
        "components": count,
        "aspect": round(aspect, 5),
        "area_fraction": round(extent, 5),
    }


def polar(
    a: np.ndarray, center: list[float], radius: float, angles: np.ndarray
) -> np.ndarray:
    u = np.rint(center[0] + radius * np.cos(angles)).astype(int)
    v = np.rint(center[1] - radius * np.sin(angles)).astype(int)
    return a[v, u].astype(float)


def ring_geometry(
    a: np.ndarray, readout: Record, scale: float
) -> tuple[float, np.ndarray, np.ndarray]:
    origin = readout["pivot"]
    radius = float(np.linalg.norm(np.array(readout["holes"][0]) - np.array(origin)))
    n = 4096
    angles = np.arange(n) * tau / n
    samples = [
        polar(a, origin, radius + delta * scale, angles)[:, :3].mean(axis=1)
        for delta in [-6, -4, -2, 0, 2, 4, 6]
    ]
    ring = np.max(samples, axis=0)
    background, identify = np.percentile(ring, (30, 90))
    if identify - background < 29:
        raise ValueError("Index ring contrast is too weak.")
    on = ring > (background + identify) / 2
    start = int(np.where(~on)[0][0])
    off_on = np.diff(np.pad(np.roll(on, -start).astype(int), 1))
    lo, hi = np.where(off_on == 1)[0], np.where(off_on == -1)[0]
    if len(lo) != len(hi):
        raise ValueError("A detent run wraps outside the calibrated polar strip.")
    ring_centers = np.sort(((lo + hi - 1) / 2 + start) % n)
    if len(ring_centers) != 32:
        raise ValueError(f"Measured {len(ring_centers)} disjoint holes instead of 32.")
    gaps = np.diff(np.r_[ring_centers, ring_centers[0] + n]) * 32 / n
    if min(gaps) < 0.88 or max(gaps) > 1.12:
        raise ValueError("The wheel's actual holes do not establish equal detents.")
    centers = np.sort(np.mod(ring_centers + n / 64, n) - n / 64) * tau / n
    return radius, centers, gaps


def angle_tool(a: np.ndarray, readout: Record, scale: float) -> tuple[int, int, Record]:
    origin = readout["pivot"]
    radius, centers, gaps = ring_geometry(a, readout, scale)
    code, margin, _contour = stock(a, readout["tag"], scale)
    rays = polar(a, origin, radius, centers).mean(axis=1)
    pin_bg = float(np.median(rays))
    pins = [int(k) for k in np.where(rays > pin_bg + 49)[0]]
    if len(pins) != 2 or pins[0] != 0:
        raise ValueError(f"Two seated endpoints must be visible: {rays.tolist()}")
    step = pins[1]
    inner = polar(a, origin, radius * 0.37, centers + tau / 64)
    fill = inner[:, 0] - inner[:, 1]
    if min(fill[:step]) < 10 or max(fill[step:]) > 8 or not 0 < step < 8:
        raise ValueError(
            f"The brass cutter does not fill the certified pin sector: {fill.tolist()}"
        )
    observation = {
        "holes": len(centers),
        "pitch_range": [round(float(min(gaps)), 6), round(float(max(gaps)), 6)],
        "seated_pin_indices": pins,
        "physical_pin_luma_guard": round(float(min(rays[pins])) - pin_bg, 6),
        "key_shape_guard": margin,
    }
    return code, step, observation


def seam_score(rgb: np.ndarray, mark: str) -> np.ndarray:
    red, green, blue = np.moveaxis(rgb.astype(float)[:, :3], -1, 0)
    if mark == "start":
        return np.minimum(red - blue, green - blue)
    if mark == "front":
        return np.minimum(blue - red, blue - green)
    return np.minimum(red - green, blue - green)


def seam_index(
    a: np.ndarray, readout: Record, scale: float
) -> tuple[list[int], Record]:
    radius, centers, gaps = ring_geometry(a, readout, scale)
    origin = readout["pivot"]
    found = {}
    probes = (0.54, 0.63, 0.72, 0.81)
    w = tau / DETENTS

    def support(angles: np.ndarray, name: str) -> np.ndarray:
        samples = [
            seam_score(polar(a, origin, radius * location, angles), name)
            for location in probes
        ]
        return np.median(samples, axis=0)

    for mark in ("start", "front", "rear"):
        scores = support(centers, mark)
        slot = int(np.argmax(scores))
        guard = float(scores[slot] - np.partition(scores, -2)[-2])
        if scores[slot] < 24 or guard < 19:
            raise ValueError(
                f"No distinct preprinted {mark} template ray: {scores.tolist()}."
            )
        spans = np.linspace(-0.45, 0.45, 181)
        offsets = spans[support(centers[slot] + w * spans, mark) > scores[slot] * 0.55]
        if not len(offsets) or max(abs(offsets)) > 0.33:
            raise ValueError(
                "A marked ray covers too much of its adjacent detent interval."
            )
        found[mark] = {
            "counterclockwise_slot": slot,
            "nearest_unmatched_slot_guard": round(guard, 4),
            "angular_color_band_in_detents": [
                round(float(x), 4) for x in (offsets.min(), offsets.max())
            ],
        }
    start = found["start"]["counterclockwise_slot"]
    indices = [
        (start - found[mark]["counterclockwise_slot"]) % DETENTS
        for mark in ("front", "rear")
    ]
    if not 0 < indices[0] < indices[1] < DETENTS:
        raise ValueError(
            f"The colored rays disagree with the signed template order: {indices}."
        )
    return indices, {
        "holes": len(centers),
        "pitch_range": [round(float(gaps.min()), 6), round(float(gaps.max()), 6)],
        "rays": found,
    }


def survey_seams(a: np.ndarray, locators: Record, scale: float, role: int) -> Record:
    marks = {
        "start": locators["start"],
        ("front" if role == 1 else "rear"): locators["middle"],
    }
    guards = {
        name: round(
            float(
                np.median(
                    seam_score(
                        (region(a, point, 4 * scale)).reshape(-1, a.shape[2]), name
                    )
                )
            ),
            4,
        )
        for name, point in marks.items()
    }
    if min(guards.values()) < 19:
        raise ValueError(
            f"An indicated survey joint lacks its colored clamp or tab: {guards}."
        )
    return guards


def read(role: int, path: Path, features: Record, width: int | None = None) -> Record:
    with Image.open(path) as content:
        bitmap = content.convert("RGB")
    reduction = width / bitmap.width if width else 1
    if width is not None:
        bitmap = bitmap.resize(
            (width, round(bitmap.height * reduction)), Image.Resampling.LANCZOS
        )
    a = np.asarray(bitmap)
    scale = bitmap.width / WIDTH

    def px(p: list[float]) -> list[float]:
        return [value * reduction for value in p]

    if role == 5:
        measured = [
            angle_tool(
                a,
                {
                    "pivot": px(p["pivot"]),
                    "tag": px(p["tag"]),
                    "holes": [px(q) for q in p["holes"]],
                },
                scale,
            )
            for p in features["tools"]
        ]
        registration = features["template"]
        indices, guard = seam_index(
            a,
            {
                "pivot": px(registration["pivot"]),
                "holes": [px(point) for point in registration["holes"]],
            },
            scale,
        )
        return {
            "template": indices,
            "template_trace": guard,
            "pieces": dict((str(code), step) for code, step, _ in measured),
            "traces": [v for _, _, v in measured],
        }

    output = {}
    details = []
    for part in features["locators"]:
        tag = {}
        if "label" in part:
            name, tag["label_guard"] = letter(a, px(part["label"]), scale)
        if "key" in part:
            key, tag["key_shape"] = locator(
                a, {**part["key"], "center": px(part["key"]["center"])}, scale
            )
        if "stamps" in part:
            result = [stock(a, px(p), scale) for p in part["stamps"]]
            code = [c for c, _, _ in result]
            tag["stamp_guards"] = [v for _, v, _ in result]
            tag["segmented_stamps_sha256"] = [d for _, _, d in result]
        if "seams" in part:
            tag["seam_hue_guards"] = survey_seams(
                a, {name: px(p) for name, p in part["seams"].items()}, scale, role
            )
        if "bolt" in part:
            # The nut face is bright inside a substantially darker circular seat.
            ox, oy = px(part["bolt"])
            direct = polar(a, [ox, oy], 9 * scale, np.arange(9) * tau / 9).mean()
            surround = polar(a, [ox, oy], 36 * scale, np.arange(16) * tau / 16).mean()
            tag["center_shaft_luma_guard"] = round(float(direct - surround), 6)
            if direct - surround < 36:
                raise ValueError(
                    "The front and rear cheeks lack a visible common shaft."
                )
        if role == 1:
            output[name] = code
        elif role == 2:
            output[key] = code
        else:
            output[name] = key
        details.append(tag)
    return {"pieces": output, "traces": details}


def packet(
    paths: dict[int, Path], features: dict[int, Record], width: int | None = None
) -> Record:
    rows = {str(i): read(i, p, features[i], width) for i, p in paths.items()}
    front, rear = (rows[str(i)]["pieces"] for i in (1, 2))
    paired = rows["3"]["pieces"] | rows["4"]["pieces"]
    cutter = rows["5"]["pieces"]
    assert set(front) == set(paired) == set(ORDER)
    assert set(rear) == set(paired.values()) == set(KEYS)
    assert set(cutter) == {"3", "4", "5"}
    courses = {
        k: [cutter[str(s)] for s in front[k] + list(reversed(rear[paired[k]]))]
        for k in ORDER
    }
    totals = {k: sum(pitches) for k, pitches in courses.items()}
    seams = {k: [sum(pitches[:2]), sum(pitches[:6])] for k, pitches in courses.items()}
    template = rows["5"]["template"]
    return {
        "front": front,
        "rear": rear,
        "mate": paired,
        "detents": DETENTS,
        "cutter": cutter,
        "totals": totals,
        "template": template,
        "seams": seams,
        "answer": "".join(
            k for k in ORDER if totals[k] == DETENTS and seams[k] == template
        ),
        "measurements": rows,
    }
