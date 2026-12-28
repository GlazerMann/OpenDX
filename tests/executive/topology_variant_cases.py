# SPDX-License-Identifier: MIT
"""Boundary extraction, dimensional stacking and reduction of structured data."""

from itertools import product

from interpolation_cases import READ, mesh_file


TOPOLOGY_VARIANT_CASES = []
TOPOLOGY_VARIANT_ERRORS = []


def rows(values):
    return "\n".join(" ".join(map(str, row)) for row in values) + "\n"


def two_cell_mesh(dimension, regular, invalid):
    """Two adjacent cells sharing a face, with optional cell invalidation."""
    counts = (3, 2, 2)[:dimension]
    spacings = (2, 3, 4)[:dimension]
    element = "quads" if dimension == 2 else "cubes"
    if regular:
        shape = " ".join(map(str, counts))
        axes = [[spacing if a == b else 0 for a in range(dimension)]
                for b, spacing in enumerate(spacings)]
        mesh = (
            f'object "positions" class gridpositions counts {shape}\n'
            + "origin" + " 0" * dimension + "\n"
            + "".join("delta " + " ".join(map(str, axis)) + "\n" for axis in axes)
            + f'object "connections" class gridconnections counts {shape}\n'
        )
    else:
        points = list(product(*(range(count) for count in counts)))
        positions = [tuple(index * spacing for index, spacing in zip(p, spacings)) for p in points]
        indices = {point: index for index, point in enumerate(points)}
        cells = [[indices[(x + base, *rest)] for x, *rest in product((0, 1), repeat=dimension)]
                 for base in (0, 1)]
        mesh = (
            f'object "positions" class array type float rank 1 shape {dimension} items {len(points)} data follows\n'
            + rows(positions)
            + f'object "connections" class array type int rank 1 shape {len(cells[0])} items 2 data follows\n'
            + rows(cells)
        )

    mesh += f'attribute "element type" string "{element}"\nattribute "ref" string "positions"\n'
    if invalid is not None:
        mesh += ('object "invalid connections" class array type unsigned byte rank 0 items 2 data follows\n'
                 + ("1 0\n" if invalid == 0 else "0 1\n")
                 + 'attribute "dep" string "connections"\n')
    mesh += ('object "mesh" class field\ncomponent "positions" value "positions"\n'
             'component "connections" value "connections"\n')
    if invalid is not None:
        mesh += 'component "invalid connections" value "invalid connections"\n'
    return mesh + "end\n"


for dimension, measure, total, half, element in (
    (2, "length", 14, 10, "lines"),
    (3, "area", 80, 52, "quads"),
):
    for regular in (False, True):
        layout = "regular" if regular else "explicit"
        for invalid in (0, 1):
            files = {"mesh.dx": two_cell_mesh(dimension, regular, invalid)}
            # The unmasked outline is computed first with validity=0.
            # Measure then excludes its invalid faces, leaving half the original
            # exterior. With validity=1 the new interface is also exposed.
            for validity, expected in ((0, total / 2), (1, half)):
                TOPOLOGY_VARIANT_CASES.append((
                    f"Measure of {layout} {dimension}D boundary with validity={validity} and cell {invalid} invalid",
                    READ + f'edge = ShowBoundary(field,{validity}); result = Measure(edge,"{measure}");',
                    (expected,), files,
                ))
        files = {"mesh.dx": two_cell_mesh(dimension, regular, None)}
        TOPOLOGY_VARIANT_CASES += [
            (f"ShowBoundary returns {element} for a {layout} {dimension}D mesh",
             READ + 'edge = ShowBoundary(field); result = Inquire(edge,"connection type");', element, files),
            (f"ShowBoundary excludes the shared interior face of a {layout} {dimension}D mesh",
             READ + f'edge = ShowBoundary(field); result = Measure(edge,"{measure}");', (total,), files),
        ]

# An independent area/perimeter check for simplices visits the triangle and
# tetrahedral boundary code paths, including normals on a closed surface.
for element, measure, expected, boundary_type in (
    ("triangles", "length", 16, "lines"),
    ("tetrahedra", "area", 32 * (3 + 3**0.5), "triangles"),
):
    files = {"mesh.dx": mesh_file(element, "float")}
    TOPOLOGY_VARIANT_CASES += [
        (f"ShowBoundary emits {boundary_type} from {element}",
         READ + 'edge = ShowBoundary(field); result = Inquire(edge,"connection type");', boundary_type, files),
        (f"ShowBoundary gives the analytic {measure} of {element}",
         READ + f'edge = ShowBoundary(field); size = Measure(edge,"{measure}");'
         f' result = Compute("$0/{expected}",size);', (1,), files),
    ]

for element, expected in (
    ("lines", 2), ("triangles", 5), ("quads", 4), ("tetrahedra", 6), ("cubes", 12),
):
    TOPOLOGY_VARIANT_CASES.append((
        f"ShowConnections emits the unique edges of explicit {element}",
        READ + 'edges = ShowConnections(field); result = Inquire(edges,"connections counts");',
        (expected,), {"mesh.dx": mesh_file(element, "float")},
    ))


# Three line slices span x=1..7 at nonuniform series positions. Stacking
# changes the traversal order without losing the association with sample data.
STACK_SERIES = (
    'a = Construct([1],[2],[4],{1 2 3 4});'
    ' b = Construct([1],[2],[4],{11 12 13 14});'
    ' c = Construct([1],[2],[4],{21 22 23 24});'
    ' series = CollectSeries(a,0.5,b,2.0,c,5.0);'
)
for axis, counts, last, values in (
    (0, (3, 4), (5, 7), (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24)),
    (1, (4, 3), (7, 5), (1, 11, 21, 2, 12, 22, 3, 13, 23, 4, 14, 24)),
):
    prefix = STACK_SERIES + f' sheet = Stack(series,{axis});'
    for label, expr, expected in (
        ("logical counts", 'result = Inquire(sheet,"connections grid counts");', counts),
        ("last point", 'p = Extract(sheet,"positions"); result = Select(p,11);', last),
        ("data ordering", 'result = Extract(sheet);', values),
        ("physical area", 'result = Measure(sheet,"area");', (27,)),
    ):
        TOPOLOGY_VARIANT_CASES.append((
            f"Stack on axis {axis} preserves {label} with nonuniform series positions",
            prefix + expr, expected,
        ))

for kind, setup in (
    ("generic group", 'g = Collect(a,b);'),
    ("named group", 'g = CollectNamed(a,"first",b,"second");'),
):
    for axis, orient in ((0, (1, 2, 3, 4, 11, 12, 13, 14)), (1, (1, 11, 2, 12, 3, 13, 4, 14))):
        TOPOLOGY_VARIANT_CASES.append((
            f"Stack converts a {kind} to a sheet on axis {axis}",
            STACK_SERIES + setup + f' output = Stack(g,{axis}); result = Extract(output);', orient,
        ))

for syntax, expected in (
    ("", (5, 7)),
    (",1", (9, 13)),
    (",[2 3]", (5, 4)),
    (",[4 2]", (2, 7)),
    (",[1 3]", (9, 4)),
):
    prefix = ('f = Construct([2 3],[2 3],[9 13]); p = Extract(f,"positions");'
              ' v = Compute("$0.x*0+7",p); f = Replace(v,f);')
    prefix += f' reduced = Reduce(f{syntax});'
    TOPOLOGY_VARIANT_CASES += [
        (f"Reduce creates the expected grid for factor {syntax[1:] or 'default'}",
         prefix + 'result = Inquire(reduced,"positions grid counts");', expected),
        (f"Reduce preserves a constant under factor {syntax[1:] or 'default'}",
         prefix + 'mean,sd,var,lo,hi = Statistics(reduced); result = List(lo,hi);', (7, 7)),
    ]

TOPOLOGY_VARIANT_CASES += [
    ("Reduce returns one result per requested factor",
     'f = Construct([0 0],[1 1],[9 13]); g = Reduce(f,{1 2 4});'
     ' a = Select(g,0); b = Select(g,1); c = Select(g,2);'
     ' ga = Inquire(a,"positions grid counts"); gb = Inquire(b,"positions grid counts");'
     ' gc = Inquire(c,"positions grid counts"); result = List(ga,gb,gc);', (9, 13, 5, 7, 2, 3)),
    ("ShowPositions samples positions on the original line",
     'f = Construct([2],[3],[9]); shown = ShowPositions(f,3); p = Extract(shown,"positions");'
     ' accepted = Compute("((int($0.x)-2)%3==0)&&($0.x>=2)&&($0.x<=26)",p);'
     ' n = Inquire(p,"items"); mean = Statistics(accepted); result = List(n,mean);', (3, 1)),
]

TOPOLOGY_VARIANT_ERRORS += [
    ("ShowBoundary rejects an unsupported validity flag",
     READ + 'result = ShowBoundary(field,2);', r"ShowBoundary.*(option|0 or 1)",
     {"mesh.dx": two_cell_mesh(2, True, None)}),
    ("Stack rejects a negative axis",
     STACK_SERIES + 'result = Stack(series,-1);', r"Stack.*dimension"),
    ("Stack rejects an unknown axis",
     STACK_SERIES + 'result = Stack(series,"w");', r"Stack.*dimension"),
    ("Stack rejects a dimension above the input rank",
     STACK_SERIES + 'result = Stack(series,2);', r"Stack.*dimension"),
    ("Stack requires series entries to have matching sizes",
     STACK_SERIES + 'c = Construct([1],[2],[3],{1 2 3}); s = CollectSeries(a,0,c,1);'
     ' result = Stack(s,0);', r"Stack.*(counts|same|match|size)"),
    ("Reduce rejects a factor below one",
     'f = Construct([0 0],[1 1],[9 13]); result = Reduce(f,0.5);', r"Reduce.*(factor|reduction|1)"),
    ("Reduce rejects a string factor",
     'f = Construct([0 0],[1 1],[9 13]); result = Reduce(f,"half");', r"Reduce.*reduction"),
    ("Reduce rejects a vector factor with too few dimensions",
     'f = Construct([0 0 0],[1 1 1],[4 5 6]); result = Reduce(f,[2 3]);',
     r"Reduce.*(dimension|factor|reduction)"),
    ("Measure rejects an unknown request",
     READ + 'result = Measure(field,"density");', r"Measure.*density",
     {"mesh.dx": mesh_file("quads", "float")}),
    ("Measure rejects a nonfield scalar",
     'result = Measure(1,"area");', r"Measure.*(class|field|group)"),
]


def indexed_geometry(points, indices, invalid=None):
    """Native field whose topology uses index arrays instead of connections."""
    dim = len(points[0])
    text = (
        f'object "positions" class array type float rank 1 shape {dim} items {len(points)} data follows\n'
        + rows(points)
    )
    for name, values, reference in indices:
        text += f'object "{name}" class array type int rank 0 items {len(values)} data follows\n'
        text += " ".join(map(str, values)) + f'\nattribute "ref" string "{reference}"\n'
    components = ["positions"] + [name for name, _, _ in indices]
    if invalid:
        component, flags = invalid
        name = f"invalid {component}"
        text += f'object "{name}" class array type unsigned byte rank 0 items {len(flags)} data follows\n'
        text += " ".join(map(str, flags)) + f'\nattribute "dep" string "{component}"\n'
        components.append(name)
    return (
        text + 'object "mesh" class field\n'
        + "".join(f'component "{name}" value "{name}"\n' for name in components)
        + "end\n"
    )


# The clockwise inner loop removes area from the first polygon. The second
# polygon is disconnected and has its own loop.
POLYGON_VERTICES = (
    (0, 0), (6, 0), (6, 5), (0, 5), (2, 1), (2, 3), (4, 3), (4, 1),
    (8, 0), (11, 0), (11, 2), (8, 2),
)
FACE_INDEX = (("faces", (0, 2), "loops"), ("loops", (0, 4, 8), "edges"),
              ("edges", tuple(range(12)), "positions"))

for label, vertices in (
    ("2D", POLYGON_VERTICES),
    ("3D", [(x, 2, y) for x, y in POLYGON_VERTICES]),
):
    files = {"mesh.dx": indexed_geometry(vertices, FACE_INDEX)}
    TOPOLOGY_VARIANT_CASES += [
        (f"Measure subtracts a hole and sums disconnected {label} faces",
         READ + 'result = Measure(field,"area");', (32,), files),
        (f"Measure returns one area per {label} face",
         READ + 'parts = Measure(field,"element"); result = Extract(parts);', (26, 6), files),
        (f"ShowConnections includes the hole outline on {label} faces",
         READ + 'edges = ShowConnections(field); result = Inquire(edges,"connections counts");',
         (12,), files),
        (f"ShowConnections measures the outer and inner borders of {label} faces",
         READ + 'edges = ShowConnections(field); result = Measure(edges,"length");', (40,), files),
        (f"Refine preserves the net area when triangulating {label} faces",
         READ + 'triangles = Refine(field,"triangles"); result = Measure(triangles,"area");', (32,), files),
        (f"Measure excludes the invalid {label} face",
         READ + 'result = Measure(field,"area");', (6,),
         {"mesh.dx": indexed_geometry(vertices, FACE_INDEX, ("faces", (1, 0)))}),
    ]

# The first polyline has two unequal segments, and the second has one. The
# distance between the lines would pollute the answer if their offsets were lost.
POLYLINE_POINTS = ((0, 0), (3, 0), (3, 4), (10, 0), (10, 5))
POLYLINE_INDEX = (("polylines", (0, 3), "edges"), ("edges", tuple(range(5)), "positions"))
for label, points in (
    ("2D", POLYLINE_POINTS),
    ("3D", [(x, 2, y) for x, y in POLYLINE_POINTS]),
):
    files = {"mesh.dx": indexed_geometry(points, POLYLINE_INDEX)}
    TOPOLOGY_VARIANT_CASES += [
        (f"Measure sums only the segments within {label} polylines",
         READ + 'result = Measure(field,"length");', (12,), files),
        (f"Measure returns one length per {label} polyline",
         READ + 'parts = Measure(field,"element"); result = Extract(parts);', (7, 5), files),
        (f"ShowConnections leaves {label} polyline segment indexes intact",
         READ + 'lines = ShowConnections(field); result = Extract(lines,"edges");',
         (0, 1, 2, 3, 4), files),
        (f"Refine converts {label} polylines to three line segments",
         READ + 'lines = Refine(field,"lines"); result = Inquire(lines,"connections counts");',
         (3,), files),
        (f"Measure excludes the invalid {label} polyline",
         READ + 'result = Measure(field,"length");', (5,),
         {"mesh.dx": indexed_geometry(points, POLYLINE_INDEX, ("polylines", (1, 0)))}),
    ]
