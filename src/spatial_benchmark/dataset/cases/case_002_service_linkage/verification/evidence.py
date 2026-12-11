"""Read calibration and spatial cues from the selected native RGB bytes."""

from __future__ import annotations

import hashlib
import json
from collections import deque
from dataclasses import asdict
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_002_service_linkage.layout import (
    OPTIONS,
    SOURCE,
)
from spatial_benchmark.dataset.cases.case_002_service_linkage.verification.bounds import (
    MARK,
    Band,
    Point,
    const,
    frame_chart,
    gaps,
    intersection,
    through_charts,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images

ImageArray = np.ndarray
Box = tuple[float, float, float, float]
EDGE = 2.5


def load(path: Path, sha256: str) -> ImageArray:
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != sha256:
        raise ValueError(f"RGB hash differs from the bound render receipt: {path}")
    return np.asarray(Image.open(path).convert("RGB"))


class Photo:
    def __init__(
        self, image: ImageArray, findings: Record, extra_radius_px: float
    ) -> None:
        self.image = image
        self.seeds = findings["projected_witness_px"]
        self.raw: Record = {}
        self.anchor_radius = MARK + extra_radius_px
        self.edge_radius = EDGE + extra_radius_px

    def mark(self, value: float) -> Band:
        return Band.mark(value, self.anchor_radius)

    def edge(self, value: float) -> Band:
        return Band.mark(value, self.edge_radius)

    def local_patch(self, name: str, half: int) -> ImageArray:
        u, v = map(round, self.seeds[name])
        return self.image[v - half : v + half + 1, u - half : u + half + 1]

    def box(self, name: str, extent: int, tolerance: int = 20) -> Box:
        """Find the complete contiguous painted witness around a reviewed crop."""
        x0, y0 = map(round, self.seeds[name])
        patch = self.local_patch(name, extent).astype(float)
        target = np.median(self.local_patch(name, 1).reshape(-1, 3), axis=0)
        dist = np.abs(patch - target)
        pixels = dist.max(axis=-1) <= tolerance
        visited = np.zeros(pixels.shape, dtype=bool)
        pending = deque([(extent, extent)])
        while pending:
            ry, rx = pending.popleft()
            if not (0 <= ry < pixels.shape[0] and 0 <= rx < pixels.shape[1]):
                continue
            if visited[ry, rx] or not pixels[ry, rx]:
                continue
            visited[ry, rx] = True
            pending.extend(((ry - 1, rx), (ry + 1, rx), (ry, rx - 1), (ry, rx + 1)))
        pixels = visited
        row_minimum = max(2, round(np.count_nonzero(pixels, axis=1).max() * 0.16))
        col_minimum = max(2, round(np.count_nonzero(pixels, axis=0).max() * 0.16))
        ys = np.flatnonzero(np.count_nonzero(pixels, axis=1) >= row_minimum)
        xs = np.flatnonzero(np.count_nonzero(pixels, axis=0) >= col_minimum)
        if not (
            len(xs) > 4
            and len(ys) > 4
            and 0 < min(xs.min(), ys.min())
            and max(xs.max(), ys.max()) < 2 * extent
        ):
            raise ValueError(
                f"Unstable native RGB segmentation for {name}: {(xs.min(), xs.max(), ys.min(), ys.max())}."
            )
        box = (
            float(x0 + xs.min() - extent),
            float(x0 + xs.max() - extent),
            float(y0 + ys.min() - extent),
            float(y0 + ys.max() - extent),
        )
        self.raw[name] = {"box": box, "core_rgb": target.tolist()}
        return box

    def point(self, name: str, extent: int, tolerance: int = 20) -> Point:
        x0, x1, y0, y1 = self.box(name, extent, tolerance)
        p = (x0 + x1) / 2, (y0 + y1) / 2
        want = self.seeds[name]
        if (
            "bore lining" not in name
            and max(abs(a - b) for a, b in zip(p, want, strict=True)) > 4
        ):
            raise ValueError(
                f"RGB center and physical witness disagree on {name}: {p} vs {want}."
            )
        return p

    def scale(self) -> Band:
        marks = []
        for i in range(1, 4):
            name = f"Rule {i}"
            x, y = map(round, self.seeds[name])
            stripe = self.local_patch(name, 12)[11:14].mean(axis=(0, 2))
            bright = stripe >= (float(stripe.max()) + float(stripe.min())) / 2
            assert bright[12]
            first = last = 12
            while first > 0 and bright[first - 1]:
                first -= 1
            while last < 24 and bright[last + 1]:
                last += 1
            assert 0 < first < last < 24
            point = (float(x + (first + last) / 2 - 12), y)
            self.raw[name] = {"stripe_center": point, "painted_columns": [first, last]}
            marks.append(point)
        a, midpoint, b = marks
        assert abs((a[0] + b[0]) / 2 - midpoint[0]) <= 2
        assert max(a[1], b[1], midpoint[1]) - min(a[1], b[1], midpoint[1]) <= 2
        return const(500) / (self.mark(b[0]) - self.mark(a[0]))

    def length(self, names: tuple[str, str]) -> Band:
        scale = self.scale()
        a, b = [self.point(name, 43) for name in names]
        assert a[0] < b[0] and abs(a[1] - b[1]) <= 2.2
        return (self.mark(b[0]) - self.mark(a[0])) * scale

    def frame(self, prefix: str) -> tuple[Point, Point, Point]:
        names = sorted(name for name in self.seeds if name.startswith(prefix))
        assert len(names) == 4
        marks = tuple(self.point(name, 37, 18) for name in names)
        return frame_chart(marks)

    def sign(self) -> int:
        first = "Internal opaque selector baffle"
        second = "Closed selector half"
        a, b = [float(np.median(self.local_patch(name, 9))) for name in (first, second)]
        if b - a < 20:
            raise ValueError(
                "The selected aperture is not visually separated from the closed half."
            )
        purple = self.point("Purple positive-side mark", 38, 18)
        gold = self.point("Square negative-side mark", 36, 18)
        assert purple[1] < min(self.seeds[first][1], self.seeds[second][1])
        assert gold[1] > max(self.seeds[first][1], self.seeds[second][1])
        self.raw["gate_levels"] = (a, b)
        return 1 if self.seeds[first][1] < self.seeds[second][1] else -1


def shoe_limits(photo: Photo) -> tuple[Band, ...]:
    scale = photo.scale()
    x, y = photo.point("Purple stationary bore lining", 70, 18)
    home_x, far_x = [photo.point(f"Keeper detent {i}", 29, 20)[0] for i in (1, 2)]
    home = (photo.mark(home_x) - photo.mark(x)) * scale
    far = (photo.mark(far_x) - photo.mark(x)) * scale
    x0, x1, y0, y1 = photo.box("Moving rectangular witness shoe", 100, 38)
    half = (photo.edge(x1) - photo.edge(x0)) * scale / const(2)
    lo = (photo.mark(y) - photo.edge(y1)) * scale
    hi = (photo.mark(y) - photo.edge(y0)) * scale
    return home, far, half, lo, hi


def registered_pucks(
    top: Photo, middle: Photo, detached: Photo
) -> dict[str, tuple[Band, Band, Band]]:
    aa, ab, ac = top.frame("Upper frame")
    ba, bb, bc = middle.frame("Upper frame")
    ma, mb, mc = middle.frame("Cassette datum")
    fa, fb, fc = detached.frame("Cassette datum")
    mount = top.point("Square installed head", 43)
    scale = top.scale()
    assert fa[0] > fb[0] and fa[1] < fc[1]
    assert ba[0] < bb[0] and ba[1] > bc[1]

    dc_width = (
        (middle.mark(mb[0]) - middle.mark(ma[0]))
        / (middle.mark(bb[0]) - middle.mark(ba[0]))
        * (top.mark(ab[0]) - top.mark(aa[0]))
        * scale
    )
    results = {}
    for option in OPTIONS:
        x0, x1, y0, y1 = detached.box(f"Witness puck {option}", 44, 20)
        assert abs((x1 - x0) - (y1 - y0)) <= 4
        u, v = (x1 + x0) / 2, (y1 + y0) / 2
        # The short material edge blend can eat a few pixels on either side.
        width = detached.edge(x1) - detached.edge(x0)
        span = detached.mark(fa[0]) - detached.mark(fb[0])
        r = width / span * dc_width / const(2)
        x = through_charts(
            (aa[0], ab[0], ba[0], bb[0], ma[0], mb[0], fa[0], fb[0], u, mount[0]),
            scale,
            1,
            top.anchor_radius,
        )
        y = through_charts(
            (aa[1], ac[1], ba[1], bc[1], ma[1], mc[1], fa[1], fc[1], v, mount[1]),
            scale,
            -1,
            top.anchor_radius,
        )
        results[option] = x, y, r
    return results


def read_packet(
    images: list[ImageArray],
    rows: list[Record],
    *,
    require_all: bool = True,
    extra_radius_px: float = 0,
) -> Record:
    photos = [
        Photo(im, row["findings"], extra_radius_px)
        for im, row in zip(images, rows, strict=True)
    ]
    left, right, top, guard, sliding, dock, detached = photos
    arm_left = left.length(("Square link head", "Elbow link hole"))
    arm_right = right.length(("Round link head", "Elbow link hole"))
    span = top.length(("Square installed head", "Round installed head"))
    sign = guard.sign()
    x, positive_y = intersection(arm_left, arm_right, span)
    y = positive_y if sign == 1 else positive_y.neg()
    home, far, half, lo, hi = shoe_limits(sliding)
    pucks = registered_pucks(top, dock, detached)
    window = (x + home - half, x + far + half, y + lo, y + hi)
    ratings, answer = gaps(window, pucks)
    midspan = span / const(2)
    midpoint_window = (midspan + home - half, midspan + far + half, y + lo, y + hi)
    midpoint_ratings, midpoint_answer = gaps(midpoint_window, pucks)
    home_window = (x + home - half, x + home + half, y + lo, y + hi)
    far_window = (x + far - half, x + far + half, y + lo, y + hi)
    home_tight = min(band.lo for band in gaps(home_window, pucks)[0].values())
    far_tight = min(band.lo for band in gaps(far_window, pucks)[0].values())
    if require_all and not all(gap.lo > 0 or gap.hi < 0 for gap in ratings.values()):
        raise ValueError(
            f"The native RGB intervals do not resolve all four options: {ratings}"
        )
    center_margin = {
        choice: min(
            x.lo - window[0].hi,
            window[1].lo - x.hi,
            y.lo - window[2].hi,
            window[3].lo - y.hi,
        )
        for choice, (x, y, _radius) in pucks.items()
    }
    return {
        "answer": answer,
        "original_sha256": [row["sha256"] for row in rows],
        "raw_boxes_by_photo": [p.raw for p in photos],
        "lengths_mm": [asdict(band) for band in (arm_left, arm_right, span)],
        "sign": sign,
        "elbow_mm": [asdict(band) for band in (x, y)],
        "shoe_mm": [asdict(band) for band in (home, far, half, lo, hi)],
        "swept_mm": [asdict(band) for band in window],
        "home_rectangle_mm": [asdict(band) for band in home_window],
        "far_rectangle_mm": [asdict(band) for band in far_window],
        "puck_mm": {
            choice: [asdict(band) for band in vals] for choice, vals in pucks.items()
        },
        "gap_mm": {choice: asdict(gap) for choice, gap in ratings.items()},
        "midpoint_shortcut": {
            "answer": midpoint_answer,
            "gap_mm": {choice: asdict(gap) for choice, gap in midpoint_ratings.items()},
        },
        "unresolved_choices": [
            choice for choice, gap in ratings.items() if gap.lo <= 0 <= gap.hi
        ],
        "minimum_signed_center_margin_mm": center_margin,
        "home_clear_gap_mm": home_tight,
        "far_clear_gap_mm": far_tight,
    }


def difference(a: ImageArray, b: ImageArray) -> Record:
    diff = np.abs(a.astype(np.int16) - b.astype(np.int16))
    scalar = diff.max(axis=-1)
    ys, xs = np.nonzero(scalar)
    integral = np.pad(scalar.astype(np.int64), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    k = 11
    centered = (
        integral[k:, k:] - integral[k:, :-k] - integral[:-k, k:] + integral[:-k, :-k]
    )
    y, x = np.unravel_index(np.argmax(centered), centered.shape)
    return {
        "peak": int(np.max(diff)),
        "mean": float(np.mean(diff)),
        "changed_over_10": int(np.count_nonzero(scalar > 10)),
        "changed_pixels": int(len(xs)),
        "changed_envelope_px": [
            int(xs.min()),
            int(ys.min()),
            int(xs.max()),
            int(ys.max()),
        ]
        if len(xs)
        else None,
        "largest_local_11px_mean": float(centered.max() / k**2),
        "largest_local_11px_top_left": [int(x), int(y)],
    }


def source(root: Path, _geometry: Record, renderer: Record) -> Record:
    by_role = {(k["variant"], k["view"]): k for k in renderer["captures_inspected"]}
    originals = original_images(root)
    derived = {}
    base = []
    for variant in VARIANTS:
        intended = [by_role[variant, i] for i in SOURCE]
        assert tuple(k["view"] for k in originals[variant]) == SOURCE
        assert tuple((k["sha256"], k["path"]) for k in intended) == tuple(
            (k["sha256"], k["path"]) for k in originals[variant]
        )
        images = [load(root / k["path"], k["sha256"]) for k in intended]
        if variant == "base":
            base = images
        derived[variant] = read_packet(images, intended)
    stress = read_packet(base, [by_role["base", i] for i in SOURCE], extra_radius_px=1)
    if (
        stress["answer"] != derived["base"]["answer"]
        or min(stress["home_clear_gap_mm"], stress["far_clear_gap_mm"]) <= 0
    ):
        raise ValueError("The +1 px readout does not preserve motion-only contact.")
    shortcut = stress["midpoint_shortcut"]
    if shortcut["answer"] == stress["answer"] or any(
        gap["lo"] <= 0 <= gap["hi"] for gap in shortcut["gap_mm"].values()
    ):
        raise ValueError("The midpoint shortcut is not separated under +1 px.")
    omissions = {}
    for role in SOURCE:
        proof = [by_role["base", role * 10 + i] for i in SOURCE]
        refs = [load(root / k["path"], k["sha256"]) for k in proof]
        result = read_packet(refs, proof, require_all=False)
        key = f"omit_{role}"
        alternative = renderer["authored_layout"]["worlds"][key]["answer"]
        unresolved = set(result["unresolved_choices"])
        answer_changes = set(alternative) ^ set(derived["base"]["answer"])
        assert answer_changes - unresolved, (key, answer_changes, unresolved)
        assert set(alternative) - unresolved == set(result["answer"]), key
        metrics = [difference(a, b) for a, b in zip(base, refs, strict=True)]
        assert metrics[role - 1]["changed_over_10"] > 1000
        for i, row in enumerate(metrics, 1):
            if i != role and (
                row["peak"] > 5
                or row["mean"] > 0.025
                or row["largest_local_11px_mean"] > 1
            ):
                raise ValueError(f"Retained image {i} leaks omission {role}: {row}.")
        omissions[key] = metrics
        derived[key] = result
    return json.loads(
        json.dumps(
            {
                "status": "conditional",
                "measurements": derived,
                "paired_omission_rgb": omissions,
                "anchor_radius_px": MARK,
                "edge_radius_px": EDGE,
                "stress_extra_radius_px": 1,
                "stress": stress,
            }
        )
    )
