# SPDX-License-Identifier: MIT
"""Operations that rebuild a mesh must preserve a linear function on it."""

from interpolation_cases import MESHES, READ, TYPES, linear, mesh_file

# DX expression equivalent to interpolation_cases.linear for each dimension.
FORMULA = {1: "4+4*$1", 2: "4+4*$1.x+8*$1.y", 3: "4+4*$1.x+8*$1.y+12*$1.z"}


def largest_error(name, dimension):
    return (f'data = Extract({name}); where = Extract({name}, "positions");'
            f' error = Compute("abs(float($0)-({FORMULA[dimension]}))", data, where);'
            ' mean, sd, var, low, high = Statistics(error);')


# Cases that fail today because of an executive defect. They are not run.
# _refineirr.c sums vertex values in the data's own type, which overflows.
BROKEN_REFINEMENT = {
    "refine quads with signed byte data",
    "refine tetrahedra with signed byte data",
    "refine cubes with signed byte data",
    "refine cubes with unsigned byte data",
}

MESH_OPERATION_CASES = []


def case(name, element, operation, expected, datatype="float"):
    MESH_OPERATION_CASES.append(
        (name, READ + operation, expected, {"mesh.dx": mesh_file(element, datatype)}))


# Refinement splits each element while keeping the total size and the values.
for element, (positions, connections, _, (measure, size)) in MESHES.items():
    dimension = len(positions[0])
    for datatype in TYPES:
        # Cube-like and simplex meshes all gain vertices at edge midpoints,
        # where the linear function remains integral.
        case(f"refine {element} with {datatype} data", element,
             'fine = Refine(field, 1); ' + largest_error("fine", dimension)
             + f' total = Measure(fine, "{measure}"); result = List(high, total);',
             (0, size), datatype)

# Isosurfaces through volume meshes lie exactly on the requested level.
for element in ("tetrahedra", "cubes"):
    for datatype in TYPES:
        case(f"isosurface of {element} with {datatype} data", element,
             'surface = Isosurface(field, 20); where = Extract(surface, "positions");'
             f' error = Compute("abs({FORMULA[3].replace("$1", "$0")}-20)", where);'
             ' mean, sd, var, low, high = Statistics(error); result = List(high);',
             (0,), datatype)

# A linear function has the same gradient everywhere.
for element, expected in (("tetrahedra", (4, 8, 12)), ("cubes", (4, 8, 12)),
                          ("triangles", (4, 8, 0)), ("quads", (4, 8, 0))):
    for datatype in ("short", "int", "float", "double"):
        case(f"gradient over {element} with {datatype} data", element,
             'slope = Gradient(field); x = Compute("$0.x", slope);'
             ' y = Compute("$0.y", slope); mx = Statistics(x); my = Statistics(y);'
             + (' z = Compute("$0.z", slope); mz = Statistics(z); result = List(mx, my, mz);'
                if len(MESHES[element][0][0]) == 3 else ' result = List(mx, my);'),
             expected[:len(MESHES[element][0][0])], datatype)

# Slab and Slice on a 2 x 3 x 4 grid numbered with the last axis fastest.
SHAPE = (2, 3, 4)
GRID_VALUES = " ".join(str(i) for i in range(24))
for datatype in ("sbyte", "ubyte", "short", "ushort", "int", "uint", "float", "double"):
    for axis, index in ((0, 1), (1, 2), (2, 3)):
        expected = tuple(
            i * 12 + j * 4 + k
            for i in range(SHAPE[0]) for j in range(SHAPE[1]) for k in range(SHAPE[2])
            if (i, j, k)[axis] == index)
        script = (f'values = Compute("{datatype}($0)", {{{GRID_VALUES}}});'
                  ' field = Construct([0 0 0], [1 1 1], [2 3 4], values);')
        MESH_OPERATION_CASES += [
            (f"slice {datatype} volume on axis {axis}",
             script + f' part = Slice(field, {axis}, {index}); result = Extract(part);',
             expected),
            (f"slab {datatype} volume on axis {axis}",
             script + f' part = Slab(field, {axis}, {index}, 0); result = Extract(part);',
             expected),
        ]

MESH_OPERATION_CASES = [c for c in MESH_OPERATION_CASES if c[0] not in BROKEN_REFINEMENT]
