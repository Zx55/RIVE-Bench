"""Background objects for the dressed workshop stage."""

from math import cos, sin
from random import Random

from spatial_benchmark.blender.objects import cylinder

from .fixtures import Surfaces, block
from .layout import at_height


def dress(mat: Surfaces) -> list[str]:
    props = []
    rag = block("Folded shop cloth", 48, 418, 0.860, 65, 114, 0.015, mat["rag"], 0.006)
    rag.rotation_euler.z = -0.16
    props.append(rag.name)
    for n, y in enumerate((397, 419, 440, 467)):
        line = block(
            f"Woven towel rib {n}",
            48 + (y - 418) * 0.16,
            y,
            0.868,
            51,
            2,
            0.0015,
            mat["paper"],
            0,
        )
        line.rotation_euler.z = -0.16
        props.append(line.name)

    tape = block(
        "Cased tape measure", 850, 404, 0.873, 47, 60, 0.045, mat["bluecase"], 0.009
    )
    tape.rotation_euler.z = -0.18
    button = block("Tape lock", 845, 395, 0.896, 20, 14, 0.0036, mat["hardware"], 0.002)
    button.rotation_euler.z = -0.18
    props.extend((tape.name, button.name))

    handle = block(
        "Oiled awl handle", 799, 572, 0.824, 69, 19, 0.022, mat["redcase"], 0.008
    )
    handle.rotation_euler.z = 0.24
    for name, x, y, length in (
        ("Awl collar", 764, 581, 15),
        ("Awl shaft", 732, 589, 60),
    ):
        part = block(name, x, y, 0.827, length, 3.6, 0.0034, mat["steel"], 0.001)
        part.rotation_euler.z = 0.24
        props.append(part.name)
    props.append(handle.name)

    ruler = block(
        "Boxwood folding ruler", 55, 174, 0.856, 74, 20, 0.005, mat["paper"], 0.002
    )
    ruler.rotation_euler.z = 0.28
    for idx in range(13):
        s = 5 * (idx - 6)
        rule = block(
            f"Ruler line {idx}",
            55 + s * cos(0.28),
            174 - s * sin(0.28),
            0.859,
            0.5,
            9 if idx % 5 == 0 else 5,
            0.0006,
            mat["ink"],
            0,
        )
        rule.rotation_euler.z = 0.28
        props.append(rule.name)
    props.append(ruler.name)

    parts = Random(879)
    for n in range(39):
        x, y = parts.uniform(36, 260), parts.uniform(567, 605)
        shim = block(
            f"Wood shaving {n}",
            x,
            y,
            0.803,
            parts.uniform(3, 12),
            parts.uniform(1.3, 3.8),
            parts.uniform(0.0008, 0.0022),
            mat["chassis"],
            0.0006,
        )
        shim.rotation_euler.z = parts.uniform(-2, 2)
        props.append(shim.name)
    for i, (x, y) in enumerate(((809, 222), (841, 233), (850, 280), (825, 297))):
        screw = cylinder(
            f"Loose machine screw {i}",
            at_height(x, y, 0.856),
            0.0042,
            0.012,
            mat["steel"],
        )
        screw.rotation_euler.y = 1.27
        props.append(screw.name)
    return props
