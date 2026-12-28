# SPDX-License-Identifier: MIT
"""Interpolation and measurement over explicit meshes of every element type.

Each mesh holds an irregularly stored linear function, so the exact value at
any interior point is known without reference to the implementation.
"""

# Positions, connections, two interior sample points and the total measure.
# The shapes are deliberately sheared or unequal so axis order matters.
MESHES = {
    "lines": ([(0,), (2,), (6,)], [(0, 1), (1, 2)], [(1,), (5,)], ("length", 6)),
    "triangles": ([(0, 0), (4, 0), (0, 4), (4, 4)], [(0, 1, 2), (1, 3, 2)],
                  [(1, 1), (3, 2)], ("area", 16)),
    "quads": ([(0, 0), (0, 4), (8, 0), (8, 4)], [(0, 1, 2, 3)],
              [(2, 1), (6, 3)], ("area", 32)),
    "tetrahedra": ([(0, 0, 0), (8, 0, 0), (0, 8, 0), (0, 0, 8)], [(0, 1, 2, 3)],
                   [(2, 2, 2), (4, 1, 1)], ("volume", 85.3333)),
    "cubes": ([(x, y, z) for x in (0, 4) for y in (0, 2) for z in (0, 4)],
              [tuple(range(8))], [(1, 1, 2), (3, .5, 3)], ("volume", 32)),
}

# Cases that fail today because of an executive defect. They are not run.
BROKEN_INTERPOLATION = {
    # linesII1D.c overwrites the matching segment number before using it.
    "map connection-dependent data over lines",
}

TYPES = ("signed byte", "unsigned byte", "short", "unsigned short", "int",
         "unsigned int", "float", "double")


def linear(point):
    # Even coefficients keep every sampled value integral for integer types.
    return 4 + sum(c * x for c, x in zip((4, 8, 12), point))


def vector(point):
    return (linear(point), 2 * linear(point))


def rows(values):
    return "\n".join(" ".join(str(x) for x in row) for row in values)


def vectors(points):
    return "{" + " ".join("[" + " ".join(str(x) for x in p) + "]" for p in points) + "}"


def mesh_file(element, datatype, function=linear, dependency="positions"):
    positions, connections, _, _ = MESHES[element]
    if dependency == "positions":
        data = [function(p) for p in positions]
    else:
        data = [3 * (i + 1) for i in range(len(connections))]
    if not isinstance(data[0], tuple):
        data = [(value,) for value in data]
    shape = f"rank 1 shape {len(data[0])}" if len(data[0]) > 1 else "rank 0"
    return f'''object "positions" class array type float rank 1 shape {len(positions[0])} items {len(positions)} data follows
{rows(positions)}
object "connections" class array type int rank 1 shape {len(connections[0])} items {len(connections)} data follows
{rows(connections)}
attribute "element type" string "{element}"
attribute "ref" string "positions"
object "data" class array type {datatype} {shape} items {len(data)} data follows
{rows(data)}
attribute "dep" string "{dependency}"
object "field" class field
component "positions" value "positions"
component "connections" value "connections"
component "data" value "data"
end
'''


READ = 'field = Import("mesh.dx", format="dx"); '

INTERPOLATION_CASES = []
for element, (positions, connections, samples, (measure, size)) in MESHES.items():
    files = {"mesh.dx": mesh_file(element, "float")}
    # One-dimensional positions are scalars in the script language.
    where = vectors(samples) if len(samples[0]) > 1 else "{1.0 5.0}"
    for datatype in TYPES:
        INTERPOLATION_CASES.append((
            f"map linear {datatype} data over {element}",
            READ + f'mapped = Map({where}, field); result = Extract(mapped);',
            tuple(linear(p) for p in samples),
            {"mesh.dx": mesh_file(element, datatype)},
        ))
    INTERPOLATION_CASES += [
        (f"map vector data over {element}",
         READ + f'mapped = Map({where}, field); result = Extract(mapped);',
         tuple(x for p in samples for x in vector(p)),
         {"mesh.dx": mesh_file(element, "float", vector)}),
        (f"map connection-dependent data over {element}",
         READ + f'mapped = Map({where}, field); result = Extract(mapped);',
         (3, 6) if len(connections) == 2 else (3, 3),
         {"mesh.dx": mesh_file(element, "float", dependency="connections")}),
        (f"measure {measure} of {element}",
         READ + f'result = Measure(field, "{measure}");', (size,), files),
        (f"measure element count of {element}",
         READ + 'sizes = Measure(field, "element"); result = Extract(sizes);',
         {"lines": (2, 4), "triangles": (8, 8), "quads": (32,),
          "tetrahedra": (85.3333,), "cubes": (32,)}[element], files),
    ]

INTERPOLATION_CASES = [c for c in INTERPOLATION_CASES if c[0] not in BROKEN_INTERPOLATION]
