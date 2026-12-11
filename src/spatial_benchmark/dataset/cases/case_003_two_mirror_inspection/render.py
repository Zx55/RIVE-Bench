"""Build an optical alignment bay with physical bounded specular returns."""

from math import pi, radians
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.layout import (
    AIM_TIP,
    BACK_BLADE_ROW,
    BACK_BLADE_X,
    BACK_BLADE_Z,
    CAMERA,
    CHARTS,
    FRAME_A_Y,
    FRAME_A_Z,
    FRAME_B_Y,
    FRAME_B_Z,
    HOOD_SLOPE_LIMIT,
    LOW_EYE_Z,
    NORTH,
    OPEN_A_Y,
    OPEN_A_Z,
    OPEN_B_Y,
    OPEN_B_Z,
    OPTICAL_SIZE,
    SCREEN_DEPTH,
    SCREEN_X,
    SCREEN_Z,
    SHOE_A_SPARE,
    SHOE_B_SPARE,
    SOUTH,
    STATIONS,
    TRACK,
    WORLDS,
    World,
    answer,
    check_optics,
    decode,
)

Object = bpy.types.Object
Scene = bpy.types.Scene
Material = bpy.types.Material
Color = tuple[float, float, float]
Materials = dict[str, Material]
FONT = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
HOOD_STOP_NAME = "Near hood physical stop"


def point_mm(*coords: float) -> Point:
    return tuple(value / 1000 for value in coords)


def box(name: str, lo: Point, hi: Point, mat: Material, bevel: float = 0.0) -> Object:
    pos = tuple((a + b) / 2 for a, b in zip(lo, hi, strict=True))
    size = tuple(b - a for a, b in zip(lo, hi, strict=True))
    return cube(name, pos, size, mat, bevel)


def millibox(
    name: str,
    x: tuple[float, float],
    y: tuple[float, float],
    z: tuple[float, float],
    mat: Material,
) -> Object:
    return box(name, point_mm(x[0], y[0], z[0]), point_mm(x[1], y[1], z[1]), mat)


def material_set(dressed: bool) -> Materials:
    diffuse = {
        "wall": (0.272, 0.282, 0.277),
        "hardware": (0.33, 0.33, 0.30),
        "steel": (0.085, 0.12, 0.122),
        "spare": (0.24, 0.215, 0.179),
        "brass": (0.59, 0.32, 0.065),
        "blue": (0.045, 0.198, 0.338),
        "ink": (0.025, 0.029, 0.026),
        "marks": (0.84, 0.74, 0.492),
        "slate": (0.222, 0.341, 0.37),
        "cover": (0.122, 0.197, 0.175),
        "station": (0.134, 0.205, 0.199),
        "equipment": (0.22, 0.17, 0.103),
    }
    materials = {
        key: g.material(key, rgb, shader="diffuse") for key, rgb in diffuse.items()
    }
    materials["floor"] = g.material("Evenly lit terrazzo", (0.55, 0.49, 0.43))
    materials["seam"] = g.material("Terrazzo fine dark joint", (0.34, 0.32, 0.29))
    if dressed:
        tree = materials["floor"].node_tree
        noise = tree.nodes.new("ShaderNodeTexNoise")
        geometry = tree.nodes.new("ShaderNodeNewGeometry")
        tree.links.new(geometry.outputs["Position"], noise.inputs["Vector"])
        noise.inputs["Scale"].default_value = 39
        texture = tree.nodes.new("ShaderNodeValToRGB")
        texture.color_ramp.elements[0].color = (0.48, 0.42, 0.37, 1)
        texture.color_ramp.elements[1].color = (0.62, 0.56, 0.49, 1)
        tree.links.new(noise.outputs["Fac"], texture.inputs["Fac"])
        tree.links.new(texture.outputs["Color"], tree.nodes["Emission"].inputs["Color"])
    for key, color in {
        "absorber": (0.012, 0.016, 0.018),
        "dark face": (0.025, 0.029, 0.029),
        "brass aperture": (0.51, 0.235, 0.048),
        "blue aperture": (0.065, 0.224, 0.415),
        "active disk": (0.76, 0.019, 0.014),
        "hood notch": (0.90, 0.65, 0.25),
        "illuminated track housing": (0.20, 0.25, 0.22),
        "illuminated track seam": (0.66, 0.62, 0.51),
    }.items():
        materials[key] = g.material(key, color)
    materials["mirror"] = g.material(
        "first-surface reflector", (1, 1, 1), shader="mirror"
    )
    return materials


def ink(
    text: str, x: float, y: float, size: float, mat: Material, z: float = 10.0
) -> Object:
    curve = bpy.data.curves.new(text, "FONT")
    curve.body = text
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.font = bpy.data.fonts.load(str(FONT), check_existing=True)
    curve.size = size / 1000
    curve.materials.append(mat)
    obj = bpy.data.objects.new(text, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = point_mm(x, y, z)
    return obj


def floor_layout(mat: Materials) -> None:
    millibox(
        "Survey stone terrazzo", (-4100, 8000), (-1900, 7000), (-25, 0), mat["floor"]
    )
    for col in range(-8, 17):
        x = col * 500
        millibox(
            "Long surveyed stone seam",
            (x - 4, x + 4),
            (-1520, 6670),
            (0, 1),
            mat["seam"],
        )
    for row in range(-3, 14):
        y = row * 500
        millibox(
            "Crossed surveyed stone seam",
            (-4050, 8000),
            (y - 4, y + 4),
            (0, 1),
            mat["seam"],
        )
    for y in (-500, 1300, 1950, 4000, 5800):
        for col in range(-3, 8):
            x = col * 1000
            millibox(
                "Inset brass column index",
                (x - 62, x + 62),
                (y - 36, y + 36),
                (0.5, 5),
                mat["brass"],
            )
            ink(str(col), x, y + 98, 74, mat["ink"])
    for x in (-3100, 600, 1500, 5200):
        for row in range(7):
            y = row * 1000
            millibox(
                "Inset slate row index",
                (x - 26, x + 26),
                (y - 57, y + 57),
                (0.5, 5),
                mat["slate"],
            )
            ink(str(row), x + 111, y + 31, 74, mat["ink"])


def face(
    name: str,
    x: float,
    y: tuple[float, float],
    z: tuple[float, float],
    normal: int,
    mat: Material,
) -> Object:
    corners = [
        point_mm(x, y[0], z[0]),
        point_mm(x, y[1], z[0]),
        point_mm(x, y[1], z[1]),
        point_mm(x, y[0], z[1]),
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(corners, [], [(0, 1, 2, 3) if normal > 0 else (3, 2, 1, 0)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(mat)
    return obj


def optical_surround(
    label: str,
    x: float,
    ray_run: int,
    frame: tuple[float, float, float],
    aperture: tuple[float, float, float],
    normal: int,
    color: Material,
    contents: Material,
    cover: str | None,
) -> None:
    f_lo, f_hi, f_h = (ray_run * float(t) for t in frame)
    a_lo, a_hi, a_h = (ray_run * float(t) for t in aperture)
    z = CAMERA[2]
    for ys, zs in (
        ((f_lo, a_lo), (z - f_h, z + f_h)),
        ((a_hi, f_hi), (z - f_h, z + f_h)),
        ((a_lo, a_hi), (z - f_h, z - a_h)),
        ((a_lo, a_hi), (z + a_h, z + f_h)),
    ):
        face(f"{label} optical surround", x, ys, zs, normal, color)
    hit_name = f"{label} opaque cover" if cover == label else f"{label} reflecting face"
    face(hit_name, x, (a_lo, a_hi), (z - a_h, z + a_h), normal, contents)


def rear_mask(w: World, absorber: Material) -> None:
    run = w.second_distance()
    f_lo, f_hi = (run * float(value) for value in FRAME_B_Y)
    f_h = run * float(FRAME_B_Z)
    z = CAMERA[2]
    for ys, zs in (
        ((0, f_lo), (1110, 2900)),
        ((f_hi, 5500), (1110, 2900)),
        ((f_lo, f_hi), (1110, z - f_h)),
        ((f_lo, f_hi), (z + f_h, 2900)),
    ):
        face("Blue apertured black mount", w.second_x, ys, zs, 1, absorber)
    millibox(
        "Common terminal optical curtain",
        (w.rail_x + 900, w.rail_x + 908),
        (2640, 6200),
        (1115, 2510),
        absorber,
    )


def fixed_hardware(mat: Materials, dressed: bool, clutter: bool) -> None:
    floor_layout(mat)
    millibox(
        "Fixed upper return backdrop",
        (-3500, -3470),
        (400, 5400),
        (1085, 2920),
        mat["absorber"],
    )
    millibox(
        "Fixed terminal light trap",
        (4860, 4870),
        (2280, 6780),
        (1130, 2870),
        mat["absorber"],
    )
    millibox(
        "Fixed forward light trap",
        (7350, 7370),
        (50, 2910),
        (1150, 2660),
        mat["absorber"],
    )
    millibox("North shell panel", (-4080, 7890), (6690, 6740), (0, 3100), mat["wall"])
    # The box surrounds a local physical stop and an opaque tube, all above the
    # floor survey camera. Its narrow aperture passes the real specular return.
    for ys, zs in (
        ((-1500, 390 * 0.153), (1000, 2600)),
        ((390 * float(HOOD_SLOPE_LIMIT), 1260), (1000, 2600)),
        ((390 * 0.153, 390 * float(HOOD_SLOPE_LIMIT)), (1000, 1800 - 390 * 0.061)),
        ((390 * 0.153, 390 * float(HOOD_SLOPE_LIMIT)), (1800 + 390 * 0.061, 2600)),
    ):
        face(HOOD_STOP_NAME, 1390, ys, zs, -1, mat["dark face"])
    # Fixed physically machined axis nicks touch the viewing hood's top and
    # bottom aperture edges. Their geometric mid-column follows the guide.
    for sign in (-1, 1):
        yy = 390 * 0.24
        z = 1800 + sign * 390 * 0.0560
        face(
            "Hood axis notch",
            1389.8,
            (yy - 0.42, yy + 0.42),
            (z - 0.60, z + 0.60),
            -1,
            mat["hood notch"],
        )
    for rail_x in (3000, 4600):
        for y in (TRACK[0], TRACK[1]):
            for dx in (-192, 192):
                cylinder(
                    "Universal canopy fixing",
                    point_mm(rail_x + dx, y + 35, 9),
                    0.038,
                    0.013,
                    mat["hardware"],
                )
    for key, (x, y) in STATIONS.items():
        cylinder(
            f"Mount {key} foot collar", point_mm(x, y, 24), 0.076, 0.046, mat["station"]
        )
        cylinder(
            f"Mount {key} centered socket",
            point_mm(x, y, 47.5),
            0.018,
            0.003,
            mat["ink"],
        )
        ink(key, x, y + 142, 111, mat["ink"])
    ink("SOUTH CHECK", 3290, 2430, 86, mat["ink"])
    ink("NORTH CHECK", 3300, 5090, 86, mat["ink"])
    millibox("Hood ground plan base", (630, 920), (-118, 119), (0, 109), mat["steel"])
    ink("HOOD", 715, 224, 83, mat["ink"])
    a, b = point_mm(*CAMERA[:2], 0), point_mm(*AIM_TIP, 0)
    g.segment(a[:2], b[:2], 0.006, 0.029, mat["brass"])
    for x, y in (CAMERA[:2], AIM_TIP):
        cylinder(
            "Brass guide datum ring", point_mm(x, y, 10), 0.037, 0.012, mat["steel"]
        )
        cylinder(
            "Brass guide pale fastener", point_mm(x, y, 17), 0.021, 0.005, mat["marks"]
        )
    if dressed:
        for x, y in ((6700, -470), (-2850, 1550), (5420, 5260), (1310, 1970)):
            millibox(
                "Fixed service cover",
                (x - 140, x + 140),
                (y - 105, y + 105),
                (0, 16),
                mat["steel"],
            )
            for dx in (-94, 94):
                cylinder(
                    "Fixed service-cover bolt",
                    point_mm(x + dx, y, 17),
                    0.010,
                    0.004,
                    mat["hardware"],
                )
    if clutter:
        for x, y in ((7210, 1210), (-3060, 2250), (5110, 6070), (5180, 1390)):
            box(
                "Closed optical fixture case",
                point_mm(x - 130, y - 107, 0),
                point_mm(x + 130, y + 107, 117),
                mat["equipment"],
                0.008,
            )
            millibox(
                "Road-case metal latch",
                (x - 71, x - 39),
                (y - 115, y - 104),
                (35, 73),
                mat["hardware"],
            )
            millibox(
                "Road-case carry badge",
                (x - 48, x + 48),
                (y - 21, y + 21),
                (116, 120),
                mat["marks"],
            )
    for x, y in (
        (-0.7, 0.2),
        (1.3, 0.2),
        (4.0, 0.7),
        (6.3, 0.6),
        (-2.6, 2.5),
        (-0.8, 2.4),
        (0.8, 2.1),
        (2.0, 2.3),
        (4.6, 2.4),
        (2.0, 5.2),
        (4.7, 5.4),
        (3.1, 3.8),
        (5.1, 3.8),
    ):
        panel = area((x, y, 1.04), 3.0, 142)
        # Common diffuse fill removes cross-bay lighting cues in the surveys.
        # Camera and glossy rays remain opaque at every physical blocker.
        panel.data.use_shadow = False


def shoe(
    mat: Materials,
    letters: str,
    active: int,
    seats: tuple[int, int],
    y: int,
    color: str,
) -> None:
    for x in seats:
        wet = x == active
        millibox(
            f"{letters} {'active' if wet else 'spare'} shoe",
            (x - 95, x + 95),
            (y - 300, y + 300),
            (0, 26),
            mat[color if wet else "spare"],
        )
        if wet:
            millibox(
                f"{letters} plane witness stripe",
                (x - 6, x + 6),
                (y - 292, y + 292),
                (26, 28),
                mat["marks"],
            )
            for dy in (-213, 213):
                cylinder(
                    f"{letters} active shoe bolt",
                    point_mm(x, y + dy, 29),
                    0.021,
                    0.010,
                    mat["steel"],
                )
        ink(letters.upper() if wet else "SPARE", x + 235, y, 80, mat["ink"])


def baffle(mat: Materials, w: World) -> None:
    for y, gaps in ((SOUTH, w.south_gaps), (NORTH, w.north_gaps)):
        edges = (SCREEN_X[0], *(v for pair in gaps for v in pair), SCREEN_X[1])
        for a, b in zip(edges[::2], edges[1::2], strict=True):
            panel = millibox(
                "Low opaque sightline screen",
                (a, b),
                (y - SCREEN_DEPTH / 2, y + SCREEN_DEPTH / 2),
                (0, SCREEN_Z),
                mat["steel"],
            )
            panel.visible_shadow = False
            for x in (a, b):
                span = (x, x + 8) if x == a else (x - 8, x)
                rim = millibox(
                    "Witnessed screen rim edge",
                    span,
                    (y - SCREEN_DEPTH / 2, y + SCREEN_DEPTH / 2),
                    (SCREEN_Z - 2, SCREEN_Z),
                    mat["brass"],
                )
                rim.visible_shadow = False


def moving_hardware(mat: Materials, w: World, cover: str | None) -> None:
    rear_mask(w, mat["absorber"])
    shoe(mat, "Brass", w.first_x, SHOE_A_SPARE, 755, "brass")
    shoe(mat, "Blue", w.second_x, SHOE_B_SPARE, 2530, "blue")
    optical_surround(
        "Brass",
        w.first_x,
        w.first_distance(),
        (*FRAME_A_Y, FRAME_A_Z),
        (*OPEN_A_Y, OPEN_A_Z),
        -1,
        mat["brass aperture"],
        mat["absorber" if cover == "Brass" else "mirror"],
        cover,
    )
    optical_surround(
        "Blue",
        w.second_x,
        w.second_distance(),
        (*FRAME_B_Y, FRAME_B_Z),
        (*OPEN_B_Y, OPEN_B_Z),
        1,
        mat["blue aperture"],
        mat["absorber" if cover == "Blue" else "mirror"],
        cover,
    )
    tx, ty = w.target()
    rad = float(w.disk_radius())
    red = cylinder(
        "Suspended red disk",
        point_mm(tx + 6, float(ty), CAMERA[2]),
        rad / 1000,
        0.012,
        mat["active disk"],
    )
    red.rotation_euler.y = pi / 2
    millibox(
        "Suspension filament",
        (tx + 7, tx + 12),
        (float(ty) - 2, float(ty) + 2),
        (CAMERA[2] + rad * 0.80, 2660),
        mat["absorber"],
    )
    millibox(
        "Opaque overhead support channel",
        (tx - 232, tx + 232),
        (TRACK[0] - 32, TRACK[1] + 20),
        (2660, 2700),
        mat["illuminated track housing"],
    )
    millibox(
        "Light seam of the overhead support",
        (tx - 8, tx + 8),
        (TRACK[0] - 22, TRACK[1] + 10),
        (2700, 2703),
        mat["illuminated track seam"],
    )
    blade = tx + BACK_BLADE_X
    millibox(
        "Short-return matte blade",
        (blade, blade + 7),
        BACK_BLADE_ROW,
        BACK_BLADE_Z,
        mat["absorber"],
    )
    ink("TRACK", tx + 392, 3810, 79, mat["ink"])
    baffle(mat, w)


def screen_test(scene: Scene, world: World) -> dict[str, bool]:
    graph = bpy.context.evaluated_depsgraph_get()
    tx, ty = world.target()
    end = Vector(point_mm(tx, float(ty), LOW_EYE_Z))
    found = {}
    for letter, (x, y) in STATIONS.items():
        start = Vector(point_mm(x, y, LOW_EYE_Z))
        diff = end - start
        cast = scene.ray_cast(
            graph, start, diff.normalized(), distance=diff.length - 0.002
        )
        if (
            cast[0]
            and cast[4].name != "Low opaque sightline screen"
            and not cast[4].name.startswith("Low opaque sightline screen.")
        ):
            raise ValueError(f"Unexpected blocker at {letter}: {cast[4].name}")
        found[letter] = not cast[0]
    if "".join(letter for letter, clear in found.items() if clear) != answer(world):
        raise ValueError(f"Mesh sightline tests disagree: {found}")
    return found


def ray_chain(scene: Scene, camera: Object, world: World, cover: str | None) -> Record:
    graph = bpy.context.evaluated_depsgraph_get()
    start = camera.location.copy()
    run = world.target_distance()
    _, ty = world.target()
    radius = float(world.disk_radius())
    points = [
        (0, 0),
        (0.42, 0),
        (-0.42, 0),
        (0, 0.42),
        (0, -0.42),
        (0.30, 0.30),
        (-0.30, -0.30),
        (-0.30, 0.30),
        (0.30, -0.30),
    ]
    wanted = ["Brass reflecting face", "Blue reflecting face", "Suspended red disk"]
    if cover == "Brass":
        wanted = ["Brass opaque cover"]
    if cover == "Blue":
        wanted = ["Brass reflecting face", "Blue opaque cover"]
    hits = []
    for dy, dz in points:
        virtual = Vector(
            point_mm(CAMERA[0] + run, float(ty) + dy * radius, CAMERA[2] + dz * radius)
        )
        loc, direction = start.copy(), (virtual - start).normalized()
        chain = []
        for demand in wanted:
            hit, point, normal, _, obj, _ = scene.ray_cast(
                graph, loc, direction, distance=32.0
            )
            if not hit or obj.name != demand:
                reason = obj.name if hit else "escape"
                raise ValueError(
                    f"Optical ray aimed at {virtual} expected {demand} but hit {reason}"
                )
            chain.append(obj.name)
            direction = direction.reflect(normal)
            loc = point + 0.00005 * direction
        hits.append(chain)
    return {
        "path": wanted,
        "supporting_disk_rays": len(hits),
        "path_check": check_optics(world),
    }


def markers(world: World, role: int) -> dict[str, Point]:
    if role == 2:
        return {
            "lens": point_mm(*CAMERA[:2], 19),
            "aim": point_mm(*AIM_TIP, 19),
            "brass": point_mm(world.first_x, 755, 28),
        }
    if role == 3:
        return {"blue": point_mm(world.second_x, 2530, 28)}
    if role == 4:
        return {"track": point_mm(world.rail_x, 3700, 2703)}
    y, gaps, letters = (
        (SOUTH, world.south_gaps, "AB")
        if role == 5
        else (NORTH, world.north_gaps, "CD")
    )
    return {
        **{letter: point_mm(*STATIONS[letter], 49) for letter in letters},
        "front": point_mm(1930, y - SCREEN_DEPTH / 2, SCREEN_Z),
        "back": point_mm(1930, y + SCREEN_DEPTH / 2, SCREEN_Z),
        **{
            f"{i}{j}": point_mm(x, y, SCREEN_Z)
            for i, gap in enumerate(gaps)
            for j, x in enumerate(gap)
        },
    }


def pixel(scene: Scene, camera: Object, v: Point) -> list[float]:
    p = world_to_camera_view(scene, camera, Vector(v))
    return [
        round(p.x * scene.render.resolution_x, 3),
        round((1 - p.y) * scene.render.resolution_y, 3),
        round(p.z, 5),
    ]


def survey(scene: Scene, camera: Object, world: World, role: int) -> Record:
    graph = bpy.context.evaluated_depsgraph_get()
    marks = markers(world, role)
    results = {key: pixel(scene, camera, p) for key, p in marks.items()}
    tx, ty = world.target()
    corners = [
        pixel(scene, camera, point_mm(tx + dx, float(ty) + dy, CAMERA[2] + dz))
        for dx in (0, 12)
        for dy in (-float(world.disk_radius()), float(world.disk_radius()))
        for dz in (-float(world.disk_radius()), float(world.disk_radius()))
    ]
    xs, ys, depth = zip(*corners, strict=True)
    if role == 4:
        covered = 0
        for dx in (0, 12):
            for dy in (-float(world.disk_radius()), 0, float(world.disk_radius())):
                loc = Vector(
                    point_mm(tx + dx, float(ty) + dy, camera.location.z * 1000)
                )
                hit, _, _, _, obj, _ = scene.ray_cast(
                    graph, loc, Vector((0, 0, -1)), distance=3.1
                )
                if not hit or "overhead support" not in obj.name:
                    raise ValueError(f"Track photo does not conceal its disk: {obj}")
                covered += 1
    elif (
        max(depth) < 0
        or max(xs) < 0
        or min(xs) > scene.render.resolution_x
        or max(ys) < 0
        or min(ys) > scene.render.resolution_y
    ):
        covered = 6
    else:
        raise ValueError(f"Unexpected disk projection in survey role {role}.")
    if not all(
        4 < p[0] < scene.render.resolution_x - 4
        and 4 < p[1] < scene.render.resolution_y - 4
        for p in results.values()
    ):
        raise ValueError(f"Cropped required survey feature in role {role}: {results}")
    return {"proposed_marks_px": results, "concealed_disk_samples": covered}


def inspection_suite(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    dressed = request.stage != "prototype"
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.cycles.max_bounces = 5
    scene.cycles.glossy_bounces = 4
    scene.cycles.diffuse_bounces = 0
    scene.cycles.use_denoising = False
    scene.render.image_settings.color_mode = "RGB"
    mat = material_set(dressed)
    fixed_hardware(mat, dressed, request.extra_clutter)
    movable: list[Object] = []
    old_state: tuple[str, str | None] | None = None

    def prepare(capture: Capture) -> Scene:
        nonlocal old_state, movable
        role, key, cover = decode(capture.view.id, capture.variant)
        if old_state != (key, cover):
            for obj in movable:
                bpy.data.objects.remove(obj, do_unlink=True)
            before = set(scene.objects)
            moving_hardware(mat, WORLDS[key], cover)
            movable = [obj for obj in scene.objects if obj not in before]
            old_state = key, cover
        dimensions = OPTICAL_SIZE if role == 1 else CHARTS[role].size
        scene.render.resolution_x, scene.render.resolution_y = dimensions
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, key, cover = decode(capture.view.id, capture.variant)
        world = WORLDS[key]
        camera.data.sensor_fit = "HORIZONTAL"
        camera.data.sensor_width = 36
        if role != 1:
            ch = CHARTS[role]
            camera.rotation_euler = (0, 0, radians(ch.roll))
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = ch.size[0] / ch.pixels_per_mm / 1000
        bpy.context.view_layer.update()
        info = (
            ray_chain(scene, camera, world, cover)
            if role == 1
            else survey(scene, camera, world, role)
        )
        return {
            "role": role,
            "state": key,
            "cover": cover,
            "size_px": [scene.render.resolution_x, scene.render.resolution_y],
            "optic": camera.data.type,
            "visible": info,
            "mesh_answers": screen_test(scene, world),
        }

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "lighting": "Shared diffuse survey fill excludes cross-bay shadows. Camera rays, specular returns and geometric visibility use opaque physical surfaces in every capture.",
            "outcomes": {key: answer(world) for key, world in WORLDS.items()},
            "captures": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "sha256": item.sha256,
                    "path": item.capture.relative_path.as_posix(),
                    "camera": item.camera,
                    "findings": item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
