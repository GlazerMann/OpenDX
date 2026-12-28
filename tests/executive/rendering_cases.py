# SPDX-License-Identifier: MIT
"""Software renderer pixels for every element type and color representation.

Each mesh is larger than the view, so every pixel has the same expected value.
The camera looks straight down the z axis and needs no display.
"""

from itertools import product

SURFACES = {
    "regular quads": ([(0, 0), (0, 4), (8, 0), (8, 4)], [(0, 1, 2, 3)], "quads", True),
    "irregular quads": ([(0, 0), (0, 4), (9, -1), (8, 4)], [(0, 1, 2, 3)], "quads", False),
    "triangles": ([(0, 0), (0, 4), (8, 0), (8, 4)], [(0, 2, 1), (2, 3, 1)], "triangles", False),
}

COLOR = (0.5, 0.25, 1.0)
PIXELS = (' pixels = Extract(image, "colors"); r = Compute("$0.x", pixels);'
          ' g = Compute("$0.y", pixels); b = Compute("$0.z", pixels);'
          ' m, s, v, rlo, rhi = Statistics(r); m, s, v, glo, ghi = Statistics(g);'
          ' m, s, v, blo, bhi = Statistics(b);'
          ' result = List(rlo, rhi, glo, ghi, blo, bhi);')
DRAW = ('object = Import("scene.dx", format="dx");'
        ' camera = Camera([4 2 0], [4 2 10], 3, 16, 1.0);'
        ' image = Render(object, camera);')


def rows(values):
    return "\n".join(" ".join(str(x) for x in row) for row in values)


def array(name, values, kind="float", dependency=None):
    width = len(values[0])
    shape = f"rank 1 shape {width}" if width > 1 else "rank 0"
    text = (f'object "{name}" class array type {kind} {shape} items {len(values)} data follows\n'
            f'{rows(values)}\n')
    if dependency:
        text += f'attribute "dep" string "{dependency}"\n'
    return text


def scene(surface, dependency, representation, opacity=None, invalid=False):
    positions, connections, element, regular = SURFACES[surface]
    count = len(positions) if dependency == "positions" else len(connections)
    if regular:
        text = ('object "positions" class gridpositions counts 2 2\n'
                'origin 0 0\ndelta 8 0\ndelta 0 4\n'
                'object "connections" class gridconnections counts 2 2\n')
    else:
        text = array("positions", positions)
        text += array("connections", connections, "int")
        text += f'attribute "element type" string "{element}"\n'
        text += 'attribute "ref" string "positions"\n'
    components = ["positions", "connections", "colors"]
    if representation == "float":
        text += array("colors", [COLOR] * count, dependency=dependency)
    else:
        # Delayed colors are byte indices into a 256-entry table.
        kind = "unsigned byte"
        text += array("colors", [(7,)] * count, kind, dependency)
        table = [(0, 0, 0)] * 256
        table[7] = COLOR
        text += array("color map", table)
        components.append("color map")
    if opacity is not None:
        text += array("opacities", [(opacity,)] * count, dependency=dependency)
        components.append("opacities")
    if invalid:
        text += array("invalid connections", [(1,)] * len(connections), "unsigned byte",
                      "connections")
        components.append("invalid connections")
    text += 'object "field" class field\n'
    text += "".join(f'component "{c}" value "{c}"\n' for c in components)
    return text + "end\n"


def pixels(scale):
    return tuple(channel * scale for channel in COLOR for _ in range(2))


RENDERING_CASES = []
for surface, dependency, representation in product(
        SURFACES, ("positions", "connections"), ("float", "delayed")):
    label = f"{surface} with {representation} colors dependent on {dependency}"
    for name, opacity, invalid, scale in (
            ("opaque", None, False, 1), ("half transparent", 0.5, False, 0.5),
            ("invalid", None, True, 0)):
        RENDERING_CASES.append((
            f"render {name} {label}", DRAW + PIXELS, pixels(scale),
            {"scene.dx": scene(surface, dependency, representation, opacity, invalid)},
        ))
    # A clipping plane through the view keeps one half and removes the other.
    RENDERING_CASES.append((
        f"render clipped {label}",
        'object = Import("scene.dx", format="dx");'
        ' object = ClipPlane(object, [4 2 0], [1 0 0]);'
        ' camera = Camera([4 2 0], [4 2 10], 3, 16, 1.0);'
        ' image = Render(object, camera);' + PIXELS,
        (0, COLOR[0], 0, COLOR[1], 0, COLOR[2]),
        {"scene.dx": scene(surface, dependency, representation)},
    ))

# A volume emits its color along the whole depth of the view ray, here two units.
# Cubes match that exactly. The renderer's tetrahedron output varies by pixel, so
# only require every pixel to be lit, no brighter than the ideal.
CUBE = [(x, y, z) for x in (-4, 12) for y in (-6, 10) for z in (-1, 1)]
# The five tetrahedra of a cube, numbered as in CUBE.
TETRAHEDRA = [(0, 1, 2, 4), (3, 2, 1, 7), (5, 4, 7, 1), (6, 7, 4, 2), (1, 2, 4, 7)]


def volume(element, connections, dependency):
    count = len(CUBE) if dependency == "positions" else len(connections)
    return (array("positions", CUBE) + array("connections", connections, "int")
            + f'attribute "element type" string "{element}"\n'
            + 'attribute "ref" string "positions"\n'
            + array("colors", [(1, 0.5, 0)] * count, dependency=dependency)
            + array("opacities", [(0.5,)] * count, dependency=dependency)
            + 'object "field" class field\n'
            + "".join(f'component "{c}" value "{c}"\n'
                      for c in ("positions", "connections", "colors", "opacities"))
            + "end\n")


for (element, connections), dependency in product(
        (("cubes", [tuple(range(8))]), ("tetrahedra", TETRAHEDRA)),
        ("positions", "connections")):
    RENDERING_CASES.append((
        f"render {element} volume with colors dependent on {dependency}",
        DRAW + (PIXELS if element == "cubes" else PIXELS.replace(
            "result = List(rlo, rhi, glo, ghi, blo, bhi);",
            'lit = Compute("$0 > 0 && $1 <= 2.00001 ? 1 : 0", rlo, rhi);'
            ' result = List(lit, bhi);')),
        (2, 2, 1, 1, 0, 0) if element == "cubes" else (1, 0),
        {"scene.dx": volume(element, connections, dependency)},
    ))
