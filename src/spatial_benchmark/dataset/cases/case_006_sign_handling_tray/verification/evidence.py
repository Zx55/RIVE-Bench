"""Read conservative source constraints from bound RGB annotations."""

from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path
from typing import Self

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_006_sign_handling_tray.layout import answer
from spatial_benchmark.dataset.packets.originals import original_images

SCALE = 83
SIGN_W, SIGN_H = 1400, 1000
TRAY_W, TRAY_H = 1600, 1200
Pixel = tuple[Fraction, Fraction]


@dataclass(frozen=True)
class Range:
    lo: Fraction
    hi: Fraction

    def __add__(self: Self, other: Self) -> Self:
        return type(self)(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self: Self, other: Self) -> Self:
        return type(self)(self.lo - other.hi, self.hi - other.lo)

    def __mul__(self: Self, other: Self) -> Self:
        return type(self).hull(a * b for a, b in product(self.ends(), other.ends()))

    def hull_with(self: Self, other: Self) -> Self:
        return type(self)(min(self.lo, other.lo), max(self.hi, other.hi))

    def __truediv__(self: Self, other: Self) -> Self:
        if other.lo <= 0 <= other.hi:
            raise ValueError("The marked frame or cord is degenerate.")
        return self * type(self)(1 / other.hi, 1 / other.lo)

    @classmethod
    def hull(cls: type[Self], values: Iterable[Fraction]) -> Self:
        points = tuple(values)
        return cls(min(points), max(points))

    def ends(self: Self) -> tuple[Fraction, Fraction]:
        return self.lo, self.hi

    def outward(self: Self) -> list[int]:
        return [floor(self.lo * SCALE), ceil(self.hi * SCALE)]

    def decimal(self: Self) -> list[float]:
        return [round(float(edge), 4) for edge in self.ends()]


def exact(value: int | float) -> Range:
    value = Fraction(value)
    return Range(value, value)


def near(value: int | float, radius: int | float) -> Range:
    value, radius = Fraction(value), Fraction(radius)
    return Range(value - radius, value + radius)


def difference(a: Pixel, b: Pixel) -> Pixel:
    return a[0] - b[0], a[1] - b[1]


def cross(a: Pixel, b: Pixel) -> Fraction:
    return a[0] * b[1] - a[1] * b[0]


def pixel_vertices(point: list[int], radius: int) -> list[Pixel]:
    return list(product(*[near(value, radius).ends() for value in point]))


@dataclass(frozen=True)
class Chart:
    bases: tuple[tuple[Pixel, Pixel, Pixel], ...]

    @classmethod
    def from_axes(cls: type[Self], axes_xy: list[list[int]], radius: int) -> Self:
        bases = tuple(
            (a, difference(b, a), difference(c, a))
            for a, b, c in product(*[pixel_vertices(p, radius) for p in axes_xy])
        )
        determinants = [cross(u, v) for _, u, v in bases]
        if max(determinants) >= 0 or min(abs(d) for d in determinants) < 90000:
            raise ValueError(
                "The annotated plane is mirrored, reversed, or degenerate."
            )
        return cls(bases)

    def point(self: Self, point: list[int], radius: int, axis: int) -> Range:
        # Vertex evaluation is exact for each rational chart coordinate over a
        # pixel box: its numerator and denominator are affine in each scalar
        # separately, and the denominator is signed throughout the box.
        return Range.hull(
            self.coordinate(difference(p, origin), u, v, axis)
            for (origin, u, v), p in product(self.bases, pixel_vertices(point, radius))
        )

    def offset(
        self: Self, first: list[int], second: list[int], radius: int, axis: int
    ) -> Range:
        first_box, second_box = (
            pixel_vertices(first, radius),
            pixel_vertices(second, radius),
        )
        return Range.hull(
            self.coordinate(difference(b, a), u, v, axis)
            for (_, u, v), (a, b) in product(self.bases, product(first_box, second_box))
        )

    @staticmethod
    def coordinate(delta: Pixel, u: Pixel, v: Pixel, axis: int) -> Fraction:
        if axis == 0:
            return TRAY_W * cross(delta, v) / cross(u, v)
        return TRAY_H * cross(u, delta) / cross(u, v)

    def one_pixel_guard(self: Self, axis: int) -> Fraction:
        # The L1 norm of the chart row guards independent horizontal and
        # vertical shifts of one pixel anywhere in the raw image.
        return max(
            abs(self.coordinate((Fraction(1), Fraction(0)), u, v, axis))
            + abs(self.coordinate((Fraction(0), Fraction(1)), u, v, axis))
            for _, u, v in self.bases
        )


def plumb_row(frame: Record, coefficients: tuple[int, int], depth: int) -> Range:
    x0, x1, x2 = (near(p[0], frame["anchor_radius_px"]) for p in frame["sign_axes_px"])
    c0, c1 = (p[0] for p in frame["cord_trace_px"])
    if (
        abs(c0 - c1) > 2
        or abs(frame["cord_trace_px"][0][1] - frame["cord_trace_px"][1][1]) < 450
    ):
        raise ValueError(
            "The red plumb cord does not have the annotated vertical span."
        )

    radius = frame["cord_radius_px"] + depth
    cord = near(c0, radius).hull_with(near(c1, radius))
    rise = x2 - x0
    if rise.lo <= 0 <= rise.hi:
        raise ValueError("The vertical cord is parallel to an annotated sign axis.")
    a, b = coefficients
    # Along the vertical image line, the affine residual a*x + b*y
    # reaches its extrema at the two chart x boundaries.
    return Range.hull(
        a * x + b * SIGN_H * (trace - corner) / (top - left)
        for left, right, top, trace in product(
            x0.ends(), x1.ends(), x2.ends(), cord.ends()
        )
        for x, corner in ((0, left), (SIGN_W, right))
    )


def signed_datums(chart: Chart, frame: Record) -> dict[str, list[float]]:
    marks = frame["signed_datums_px"]
    radius = frame["anchor_radius_px"]
    red, blue = [
        chart.point(marks[key], radius, 0) for key in ("red_triangle", "blue_dots")
    ]
    if red.hi >= 0 or blue.lo <= TRAY_W:
        raise ValueError(
            "The red and blue datums do not establish the same tray handedness."
        )
    red_y, blue_y = [
        chart.point(marks[key], radius, 1) for key in ("red_triangle", "blue_dots")
    ]
    if min(red_y.lo, blue_y.lo) < 75 or max(red_y.hi, blue_y.hi) > 265:
        raise ValueError(
            "The red and blue marks must be on the same end of their respective rims."
        )
    return {
        "red_x": red.decimal(),
        "blue_x": blue.decimal(),
        "red_y": red_y.decimal(),
        "blue_y": blue_y.decimal(),
    }


def tray_measurements(
    loaded: Record,
    empty: Record,
    xs: Range,
    ys: Range,
    depth_allowance_px: dict[str, int],
) -> Record:
    c3, c4 = [
        Chart.from_axes(frame["tray_axes_px"], frame["anchor_radius_px"])
        for frame in (loaded, empty)
    ]
    registration = [signed_datums(c3, loaded), signed_datums(c4, empty)]

    p0, p1, p2 = loaded["sign_axes_px"]
    radius = loaded["sign_anchor_radius_px"]
    shrink_limit = Fraction(depth_allowance_px["sign_radial_scale_ppm"], 1_000_000)
    depth_factor = Range(1 - shrink_limit, Fraction(1))
    principal = [c3.point([640, 480], 0, axis) for axis in (0, 1)]
    origins = [c3.point(p0, radius, axis) for axis in (0, 1)]
    u = [depth_factor * c3.offset(p0, p1, radius, axis) for axis in (0, 1)]
    v = [depth_factor * c3.offset(p0, p2, radius, axis) for axis in (0, 1)]
    corrected = [
        apparent + Range(Fraction(0), shrink_limit) * (center - apparent)
        for apparent, center in zip(origins, principal, strict=True)
    ]
    x_pad = near(0, ceil(c3.one_pixel_guard(0) * depth_allowance_px["sign_to_tray"]))
    mark_x = c3.point(loaded["diamond_px"], radius, 0) + x_pad
    clip_x = c3.point(loaded["clip_knee_px"], radius, 0) + x_pad
    if clip_x.hi >= mark_x.lo or u[0].hi >= -1000:
        raise ValueError(
            "The diamond and clipped corner do not establish the half turn."
        )

    origin = corrected[0]
    drift = (u[0] + exact(SIGN_W)) * xs / exact(SIGN_W)
    drift += v[0] * ys / exact(SIGN_H)
    projected = origin - xs + drift
    projected_y = corrected[1] + u[1] * xs / exact(SIGN_W) + v[1] * ys / exact(SIGN_H)

    socket_r = empty["socket_radius_px"]
    rail_bands: dict[str, Range] = {}
    for rail, (lower, upper) in empty["socket_centers_px"].items():
        socket_error = [
            near(
                0, ceil(c4.one_pixel_guard(axis) * depth_allowance_px["socket_to_tray"])
            )
            for axis in (0, 1)
        ]
        ends_y = [
            c4.point(center, socket_r, 1) + socket_error[1] for center in (lower, upper)
        ]
        if not ends_y[0].hi < projected_y.lo <= projected_y.hi < ends_y[1].lo:
            raise ValueError(
                "The projected weight line must fall between both socket rows."
            )
        ends_x = [
            c4.point(center, socket_r, 0) + socket_error[0] for center in (lower, upper)
        ]
        rail_bands[rail] = ends_x[0].hull_with(ends_x[1])

    return {
        "origin": origin.outward(),
        "clip_x": clip_x.outward(),
        "diamond_x": mark_x.outward(),
        "drift": drift.outward(),
        "rails": {rail: band.outward() for rail, band in rail_bands.items()},
        "projected_x_mm": projected.decimal(),
        "projected_y_mm": projected_y.decimal(),
        "rail_x_mm": {rail: band.decimal() for rail, band in rail_bands.items()},
        "signed_datums_mm": registration,
    }


def measure(frames: list[Record], depth: dict[str, int]) -> Record:
    one, two, loaded, empty = frames
    first = plumb_row(one, (1, 1), depth["cord_to_sign"])
    second = plumb_row(two, (-2, 5), depth["cord_to_sign"])
    x_local = (exact(5) * first - second) / exact(7)
    y_local = first - x_local
    tray = tray_measurements(loaded, empty, x_local, y_local, depth)
    return tray | {
        "line_one": first.outward(),
        "line_two": second.outward(),
        "center_x": x_local.outward(),
        "center_local_x_mm": x_local.decimal(),
        "center_local_y_mm": y_local.decimal(),
    }


def bind_omission_audit(root: Path, geometry: Record, world: Record) -> Record:
    path = root / "private/omission-audit.json"
    audit = read_json(path)
    captures = {
        row["view"]: row["sha256"]
        for row in world["captures_inspected"]
        if row["variant"] == "base"
    }
    if set(audit["omissions"]) != {"1", "2", "3", "4"}:
        raise ValueError("A complete audit must rerender all four omitted-view worlds.")
    for omitted, comparison in audit["omissions"].items():
        if set(comparison["frames"]) != {"1", "2", "3", "4"}:
            raise ValueError(
                "Each omission receipt must cover all four camera positions."
            )
        data = geometry["states"]["base"][f"omit_{omitted}"]
        if (
            comparison["answer"] != answer(data)
            or audit["base_answer"] == comparison["answer"]
        ):
            raise ValueError(
                "The photographed counterworld must change the exact answer."
            )
        for original, frame in comparison["frames"].items():
            anticipated = 4 * int(omitted) + int(original)
            if (
                captures[int(original)] != frame["original_sha256"]
                or frame["control_view"] != anticipated
                or captures[anticipated] != frame["control_sha256"]
                or frame["retained"] != (original != omitted)
            ):
                raise ValueError(
                    "The audit files do not match their rerendered captures."
                )
            if frame["retained"] and (
                frame["max_channel_delta"] > 2
                or frame["largest_mean_9px_patch_delta"] > 0.5
            ):
                raise ValueError("A retained frame displays a counterworld cue.")
    return {"sha256": sha(path.read_bytes()), "omissions": audit["omissions"]}


def source(root: Path, geometry: Record, world: Record) -> Record:
    observations_path = root / "observations.json"
    observations = read_json(observations_path)
    originals = original_images(root)
    if observations["inputs_sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError(
            "The pixel annotations must bind the frozen selection manifest."
        )
    expected_fields = (
        "max_cord_horizontal_plane_shift_px",
        "max_sign_to_tray_shift_px",
        "max_socket_datum_to_tray_shift_px",
    )
    depth = observations["depth_allowance_px"]
    depth_keys = ("cord_to_sign", "sign_to_tray", "socket_to_tray")
    world_rows = {
        (row["variant"], row["view"]): row for row in world["captures_inspected"]
    }
    readings = {}
    for variant, rows in originals.items():
        frames = observations["frames"][variant]
        if len(rows) != 4 or len(frames) != 4:
            raise ValueError("Exactly four ordered source images are necessary.")
        for n, (row, annotation) in enumerate(zip(rows, frames, strict=True), start=1):
            if (
                row["view"] != n
                or annotation["view"] != n
                or row["sha256"] != annotation["sha256"]
            ):
                raise ValueError(
                    "Annotations must match the selected RGB bytes and image order."
                )
            archive = world_rows[(variant, n)]
            if archive["sha256"] != row["sha256"]:
                raise ValueError(
                    "Original capture and Blender visibility receipt disagree."
                )
            key_n = max(n - 2, 0)
            shift = archive["findings"][expected_fields[key_n]]
            # The receipt uses the ferrule center 1 mm below the deck. The
            # selected dark aperture can sit up to 4 mm below the deck.
            if n == 4:
                shift *= 4
            if shift > depth[depth_keys[key_n]]:
                raise ValueError(
                    "A measured depth correction exceeds its image annotation budget."
                )
            if n == 3:
                plane = geometry["scene_planes"]["tray_z_m"]
                height = archive["findings"]["sign_front_world"][0][2]
                camera = archive["camera"]["matrix_world"][2][3]
                radial_shrink_ppm = 1_000_000 * (height - plane) / (camera - plane)
                if not 0 <= radial_shrink_ppm <= depth["sign_radial_scale_ppm"]:
                    raise ValueError(
                        "The evaluated sign depth exceeds the radial reprojection budget."
                    )
        reading = measure(frames, depth)
        lo, hi = reading["projected_x_mm"]
        answers = ""
        decision_margins = {}
        for letter, (lower, upper) in geometry["tray"]["options"].items():
            a, b = (reading["rail_x_mm"][str(i)] for i in (lower, upper))
            in_margin = min(lo - a[1], b[0] - hi)
            out_margin = max(a[0] - hi, lo - b[1])
            if max(in_margin, out_margin) <= 0:
                raise ValueError(
                    f"Original positions do not separate option {letter} in {variant}."
                )
            if in_margin > 0:
                answers += letter
            decision_margins[letter] = round(max(in_margin, out_margin), 3)
        readings[variant] = reading | {"answer": answers, "margin_mm": decision_margins}

    audit = bind_omission_audit(root, geometry, world) if world["extra_clutter"] else {}
    return {
        "observations_sha256": sha(observations_path.read_bytes()),
        "depth_allowance_px": depth,
        "readings": readings,
        "image_observations": observations["frames"],
        "premises": observations["premises"],
        "omission_rgb_audit": audit,
    }
