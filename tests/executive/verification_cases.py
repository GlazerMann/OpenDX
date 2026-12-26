# SPDX-License-Identifier: MIT
"""Parameterized verification of executive algorithms and file representations.

Use independently calculated reference values and small deterministic fixtures.
The cases share the ordinary executive runner and require no Python packages.
"""

from itertools import permutations, product
from struct import pack

from advanced_cases import LINE, POINTS, RECTANGLE, VOLUME
from coverage_cases import literal
from pipeline_cases import GENERAL, PATH, SURFACE, general_fixture


# Values are small enough to be represented exactly even as unsigned bytes.
# Exercise duplicate keys, nonmonotonic order, and both ends of a lookup.
CASTS = ("sbyte", "ubyte", "short", "ushort", "int", "uint", "float", "double")
TYPED = [
    (f"{cast} {operation}",
     f' typed = Compute("{cast}($0)", {{6 2 4 2 8 0}});' + script,
     expected)
    for cast in CASTS
    for operation, script, expected in (
        ("ascending sort", ' result = Sort(typed);', (0, 2, 2, 4, 6, 8)),
        ("descending sort", ' result = Sort(typed,1);', (8, 6, 4, 2, 2, 0)),
        ("select complement", ' result = Select(typed,{1 4},1);', (6, 4, 2, 0)),
        ("indexed table lookup", ' result = Lookup({5 0 3 1},typed);', (0, 6, 2, 2)),
        ("array mean", ' result = Statistics(typed);', (22 / 6,)),
        ("array extrema",
         ' mean,sd,var,lo,hi = Statistics(typed); result = List(lo,hi);', (0, 8)),
        ("histogram with explicit bounds",
         ' h = Histogram(typed,5,0,10); result = Extract(h);', (1, 2, 1, 1, 1)),
        ("field sorting retains positional association",
         ' f = Construct([0],[1],[6],typed); sorted = Sort(f);'
         ' pos = Extract(sorted,"positions"); result = Select(pos,{0 5});', (5, 4)),
        ("field statistics",
         ' f = Construct([0],[1],[6],typed); mean,sd,var = Statistics(f);'
         ' result = var;', (sum((x - 22 / 6)**2 for x in (6, 2, 4, 2, 8, 0)) / 5,)),
        ("field masking and statistics",
         ' f = Construct([0],[1],[6],typed); chosen = Include(f,2,6,cull=0);'
         ' result = Statistics(chosen);', (3.5,)),
    )
]


# Test the input readers independently of the OpenDX exporter. The general
# format supports record and vector layouts as well as text and both byte
# orders. Use distinct multibyte values and non-symmetric data.
FORMATS = (
    ("signed byte", "b", (-12, 3, 7, -8, 11, 0)),
    ("unsigned byte", "B", (251, 3, 7, 128, 11, 0)),
    ("short", "h", (-513, 3, 701, -80, 1025, 0)),
    ("unsigned short", "H", (513, 3, 701, 32777, 1025, 0)),
    ("int", "i", (-513, 3, 70001, -80, 65537, 0)),
    ("unsigned int", "I", (513, 3, 70001, 80, 65537, 0)),
    ("float", "f", (-12.25, 0.125, 7.5, -8, 11, 0)),
    ("double", "d", (-12.25, 0.125, 7.5, -8, 11, 0)),
)
ENCODINGS = (("text", None), ("lsb binary", "<"), ("msb binary", ">"))


def encoded(values, code, endian):
    if endian is None:
        return " ".join(map(str, values)) + "\n"
    return pack(f"{endian}{len(values)}{code}", *values)


GENERAL_READERS = [
    (f"general {typename} {encoding} {majority} majority",
     GENERAL + ' result = Extract(field);', values,
     general_fixture(encoded(values if majority == "row" else
                             tuple(values[i] for i in (0, 3, 1, 4, 2, 5)),
                             code, endian),
                     format=encoding, majority=majority, types=typename))
    for typename, code, values in FORMATS
    for encoding, endian in ENCODINGS
    for majority in ("row", "column")
] + [
    (f"general {typename} vector {encoding}",
     GENERAL + ' result = Extract(field);', tuple(x for v in values for x in (v, 2)),
     general_fixture(encoded(tuple(x for v in values for x in (v, 2)), code, endian),
                     format=encoding, types=typename, structure="2-vector",
                     interleaving="record-vector"))
    for typename, code, values in FORMATS
    for encoding, endian in ENCODINGS
]


# These native DX arrays are authored here, not produced by Export. Verify
# numeric representation, ordering, and binary versus ASCII parsing directly.
def dx_array(typename, values, code, encoding, endian, *, vector=False):
    rank_shape = "rank 1 shape 2" if vector else "rank 0"
    items = len(values) // (2 if vector else 1)
    if endian is None:
        return (f'object "sample" class array type {typename} {rank_shape} '
                f'items {items} data follows\n' + encoded(values, code, endian) + "end\n")
    header = (f'object "sample" class array type {typename} {rank_shape} '
              f'items {items} {encoding} data follows\n')
    return header.encode("ascii") + encoded(values, code, endian) + b"\nend\n"


NATIVE_READERS = [
    (f"native {typename} {encoding} {shape}",
     ' result = Import("independent.dx",format="dx");', values,
     {"independent.dx": dx_array(typename, values, code, encoding, endian,
                                vector=shape == "vector")})
    for typename, code, values in FORMATS
    for encoding, endian in ENCODINGS
    for shape in ("scalar", "vector")
]


# Check several expression dispatch paths, including mixed types and rank-one
# results. The expected values below do not use expressions evaluated by DX.
MATH = [
    (f"compute {name}", f' result = Compute("{expression}");', expected)
    for name, expression, expected in (
        ("integer sign", "sign(-12)", (-1,)),
        ("integer remainder", "17%5", (2,)),
        ("boolean conjunction and disjunction", "(3<4)&&(1==1)", (1,)),
        ("boolean negation", "!(2>3)", (1,)),
        ("floating modulus", "mod(5.5,2.0)", (1.5,)),
        ("integer exponent", "pow(3,3)", (27,)),
        ("mixed floating precision", "double(0.25)+float(0.5)", (0.75,)),
        ("absolute value", "abs(-8.5)", (8.5,)),
        ("integer truncation", "int(-3.75)", (-3,)),
        ("natural logarithm", "ln(exp(2.0))", (2,)),
        ("common logarithm", "log10(1000.0)", (3,)),
        ("sine", "sin(0.0)", (0,)),
        ("cosine", "cos(0.0)", (1,)),
        ("arctangent", "atan(0.0)", (0,)),
        ("vector sum", "[1,2,3]+[4,5,6]", (5, 7, 9)),
        ("broadcast vector scaling", "2*[1,2,3]", (2, 4, 6)),
        ("vector division", "[2.0,4,8]/2", (1, 2, 4)),
        ("orthogonal cross product", "cross([1,0,0],[0,1,0])", (0, 0, 1)),
        ("reverse cross product", "cross([0,1,0],[1,0,0])", (0, 0, -1)),
        ("nonunit cross product", "cross([2,0,0],[0,3,0])", (0, 0, 6)),
        ("complex real extraction", "real(complex(2,3)+complex(4,-5))", (6,)),
        ("complex imaginary extraction", "imag(complex(2,3)+complex(4,-5))", (-2,)),
        ("complex subtraction", "real(complex(7,3)-complex(2,1))", (5,)),
        ("complex negation", "imag(-complex(2,3))", (-3,)),
    )
] + [
    ("compute independently applied conditional",
     ' result = Compute("$0>0 ? $0*2 : -$0", {-3 0 1 4});', (3, 0, 2, 8)),
    ("compute list-to-list multiplication",
     ' result = Compute("$0*$1", {1 2 3}, {4 5 6});', (4, 10, 18)),
    ("compute string equality",
     ' result = Compute("$0==$1", {"a" "b" "c"}, {"a" "x" "c"});', (1, 0, 1)),
    ("compute vector components across a list",
     ' result = Compute("$0.z-2*$0.x", {[1 2 3] [4 5 6]});', (1, -2)),
]


# Independently compute the coordinates and data in each planar slice. Use
# distinct dimensions so that a mistaken axis or stride is observable.
COUNTS = (2, 3, 4)
XYZ = tuple(product(*(range(n) for n in COUNTS)))
VALUES = tuple(100*x + 10*y + z for x, y, z in XYZ)
GRID = ' field = Construct([0 0 0], [1 1 1], [2 3 4], ' + literal(VALUES) + ');'
GRID_CASES = [
    (f"slice along axis {axis} at index {index}",
     GRID + f' plane = Slice(field,{axis},{index}); result = Extract(plane);',
     tuple(value for point, value in zip(XYZ, VALUES) if point[axis] == index))
    for axis, count in enumerate(COUNTS)
    for index in range(count)
] + [
    (f"transpose {order} and inverse preserves coordinates",
     GRID + f' transposed = Transpose(field,{literal(order)});'
     f' restored = Transpose(transposed,{literal(tuple(order.index(i) for i in range(3)))});'
     ' result = Extract(restored,"positions");',
     tuple(x for point in XYZ for x in point))
    for order in permutations(range(3))
] + [
    (f"stack slices along axis {axis} preserves the complete signal",
     GRID + f' planes = Slice(field,{axis}); restored = Stack(planes,{axis});'
     ' result = Extract(restored);', VALUES)
    for axis in range(3)
] + [
    (f"slab along axis {axis} starting at {index}",
     GRID + f' slab = Slab(field,{axis},{index},1); result = Extract(slab);',
     tuple(value for point, value in zip(XYZ, VALUES) if index <= point[axis] <= index + 1))
    for axis, count in enumerate(COUNTS)
    for index in range(count-1)
]


# Verify interpolation and differential operators using linear functions, for
# which exact results are known on both regular and subdivided meshes.
SCIENTIFIC = [
    (f"{mesh_name} gradient of affine scalar field {coeffs}",
     VOLUME + (f' {mesh} p = Extract(mesh,"positions");'
               f' values = Compute("{coeffs[0]}*$0.x+{coeffs[1]}*$0.y+{coeffs[2]}*$0.z+2",p);'
               ' scalar = Replace(values,mesh); gradient = Gradient(scalar);'
               ' v = Extract(gradient);'
               f' err = Compute("mag($0-[{coeffs[0]},{coeffs[1]},{coeffs[2]}])",v);'
               ' result = Statistics(err);'), (0,))
    for mesh_name, mesh in (("regular", "mesh = field;"),
                            ("tetrahedral", 'mesh = Refine(field,"tetrahedra");'))
    for coeffs in ((2, -3, 4), (0, 0, 0), (-2, 1, 0), (0, 0, -5))
] + [
    (f"{mesh_name} {quantity} of rotational vector field",
     VOLUME + f' {mesh} p = Extract(mesh,"positions");'
     ' v = Compute("[-$0.y,$0.x,0.0]",p); vector = Replace(v,mesh);'
     ' div,curl = DivCurl(vector);'
     + (' result = Extract(div);' if quantity == "divergence" else ' result = Extract(curl);'),
     (0,) * 8 if quantity == "divergence" else (0, 0, 2) * 8)
    for mesh_name, mesh in (("regular", "mesh = field;"),
                            ("tetrahedral", 'mesh = Refine(field,"tetrahedra");'))
    for quantity in ("divergence", "curl")
] + [
    (f"map linearly interpolated scalar at {positions}",
     ' mapping = Construct([0.0],[2.0],[3],{1.0 7.0 13.0});'
     f' result = Map({literal(positions)},mapping);',
     tuple(1 + 3*x for x in positions))
    for positions in ((0.0, 2.0, 4.0), (0.5, 1.5, 2.5), (3.75, 0.25, 2.25))
] + [
    (f"measure triangle area after uniform scale {factor}",
     RECTANGLE + f' triangles = Refine(field,"triangles"); scaled = Scale(triangles,{factor});'
     ' result = Measure(scaled,"area");', (12 * factor**2,))
    for factor in (0.5, 2, 3)
] + [
    (f"DFT inverse of non-power-of-two signal {rows}x{cols}",
     f' f = Construct([0 0],[1 1],[{rows} {cols}],{literal(tuple(float(i % 5 - 2) for i in range(rows * cols)))});'
     ' spectrum = DFT(f); restored = DFT(spectrum,"inverse"); data = Extract(restored);'
     ' result = Compute("real($0)",data);',
     tuple(i % 5 - 2 for i in range(rows * cols)))
    for rows, cols in ((2, 3), (3, 2), (3, 3), (3, 5))
]


# Exercise spreadsheet parsing independent of the native and general formats.
SPREADSHEETS = [
    (f"spreadsheet {name} reads integer column",
     f' f = ImportSpreadsheet("samples.txt","{delimiter}",labelline=1);'
     ' result = Extract(f,"number");', (11, -2, 33), {"samples.txt": content})
    for name, delimiter, content in (
        ("semicolon", ";", "name;number\nalpha;11\nbeta;-2\ngamma;33\n"),
        ("tab", "\\t", "name\tnumber\nalpha\t11\nbeta\t-2\ngamma\t33\n"),
        ("space", " ", "name number\nalpha 11\nbeta -2\ngamma 33\n"),
        ("CRLF", ",", "name,number\r\nalpha,11\r\nbeta,-2\r\ngamma,33\r\n"),
        ("no final newline", ",", "name,number\nalpha,11\nbeta,-2\ngamma,33"),
    )
] + [
    (f"spreadsheet numeric subset {start} to {end} by {delta}",
     f' f = ImportSpreadsheet("samples.csv",",",labelline=1,start={start},end={end},delta={delta});'
     ' result = Extract(f,"reading");', tuple(10 * (i + 1) for i in range(start, end + 1, delta)),
     {"samples.csv": "reading,other\n" + "".join(f"{10*i},{i}\n" for i in range(1,7))})
    for start, end, delta in ((0, 5, 1), (1, 4, 1), (0, 5, 2), (1, 5, 2), (0, 5, 3))
]


# Validate paths in modules whose geometry-specific branches are not exercised
# by the numeric and file-reader matrices. Use invariant geometry/data checks
# rather than depending on renderer-specific floating-point pixels.
VISUALIZATION = [
    (f"glyph {kind} produces positive area at every position",
     POINTS + f' glyph = Glyph(field,"{kind}",scale=0.25);'
     ' area = Measure(glyph,"area"); result = Compute("$0>0",area);', (1,))
    for kind in ("square", "circle", "diamond", "sphere", "cube")
] + [
    (f"glyph {kind} scales quadratically in area",
     ' f = Construct({[0.0 0.0] [2.0 0.0]},data={1.0 1.0});'
     f' a = Glyph(f,"{kind}",scale=0.25); b = Glyph(f,"{kind}",scale=0.5);'
     ' area1 = Measure(a,"area"); area2 = Measure(b,"area");'
     ' result = Compute("$1/$0",area1,area2);', (4,))
    for kind in ("square", "circle", "sphere", "diamond", "cube")
] + [
    (f"tube with {sides} sides and {style} caps has positive surface area",
     PATH + f' tube = Tube(colored,0.5,{sides},"{style}");'
     ' area = Measure(tube,"area"); result = Compute("$0>0",area);', (1,))
    for sides in (4, 8, 16)
    for style in ("flat", "sphere")
] + [
    (f"simplify planar {kind} mesh preserves area",
     ' f = Construct([0.0 0 0],[1.0 1 1],[4 4 1],'
     ' {0.0 1 2 3 1 2 3 4 2 3 4 5 3 4 5 6});'
     + (' mesh = Refine(f,"triangles");' if kind == "triangular" else ' mesh = f;')
     + ' simplified = SimplifySurface(mesh,0.01,0.01);'
       ' result = Measure(simplified,"area");', (9,))
    for kind in ("quadrilateral", "triangular")
] + [
    (f"simplify planar surface with boundary flag {boundary}",
     SURFACE + ' mesh = Refine(field,"triangles");'
     f' simplified = SimplifySurface(mesh,0.01,0.01,volume=0,boundary={boundary});'
     ' points = Extract(simplified,"positions");'
     ' z = Compute("abs($0.z)",points); result = Statistics(z);', (0,))
    for boundary in (0, 1)
] + [
    (f"grayscale intensity starts at {start} and spans {span}",
     LINE + f' mapped = AutoGrayScale(field,start={start},range={span});'
     ' rgb = Extract(mapped,"colors"); result = Select(rgb,{0 4});',
     (start,) * 3 + (start + span,) * 3)
    for start, span in ((0.0, 0.5), (0.25, 0.5), (0.5, 0.25))
] + [
    (f"grayscale opacity of {opacity}",
     RECTANGLE + f' mapped = AutoGrayScale(field,opacity={opacity});'
     ' alpha = Extract(mapped,"opacities"); result = Statistics(alpha);', (opacity,))
    for opacity in (0.125, 0.5, 0.75)
] + [
    (f"constant field {kernel} filter is zero",
     ' f = Construct([0 0],[1 1],[5 5],' + literal((7.0,) * 25) + ');'
     f' filtered = Filter(f,"{kernel}"); values = Extract(filtered);'
     ' error = Compute("abs($0)",values); result = Statistics(error);', (0,))
    for kernel in ("sobel", "prewitt", "laplacian:2d", "roberts", "compass:n", "line:e-w")
] + [
    (f"constant 3D field {kernel} filter preserves signal",
     ' f = Construct([0 0 0],[1 1 1],[3 3 3],' + literal((5.0,) * 27) + ');'
     f' filtered = Filter(f,"{kernel}"); values = Extract(filtered);'
     ' err = Compute("abs($0-5)",values); result = Statistics(err);', (0,))
    for kernel in ("box:3d", "6-connected", "26-connected")
] + [
    ("histogram of two-dimensional samples inside explicit bounds",
     ' h = Histogram({[0.25 0.25] [0.25 1.25] [1.25 0.25] [1.25 1.25]},'
     '[2 2],[0 0],[2 2],[0 0]); result = Extract(h);', (1, 1, 1, 1)),
    ("histogram of two-dimensional samples includes an outlying point",
     ' h = Histogram({[0.25 0.25] [0.25 1.25] [1.25 0.25] [1.25 1.25] [3.0 3.0]},'
     '[2 2],[0 0],[2 2],[1 1]); result = Extract(h);', (1, 1, 1, 2)),
] + [
    (f"plot with explicit tick labels and grid style {grid}",
     LINE + f' plot = Plot(field,grid={grid},frame=2,xticklocations={{0.0 2 4}},'
     ' xticklabels={"start" "middle" "end"},annotation="all",colors="white");'
     ' camera = AutoCamera(plot,resolution=48); image = Render(plot,camera);'
     ' result = Inquire(image,"is image");', (1,))
    for grid in (0, 1, 2, 3)
]


VISUALIZATION += [
    (f"vector {kind} glyph has nonzero geometry",
     POINTS + ' vectors = Replace({[1.0 0] [0.0 1] [-1.0 0] [0.0 -1]},field);'
     f' glyph = Glyph(vectors,"{kind}",scale=0.25);'
     ' count = Inquire(glyph,"positions counts"); result = Compute("$0>4",count);', (1,))
    for kind in ("arrow2D", "needle2D", "rocket2D")
]


# Exercise categorical statistics using each supported numeric data type. The
# category assignment is independent of storage type.
CATEGORIES = [
    (f"category {op} for {cast} values",
     f' values = Compute("{cast}($0)",{{2 4 6 8 10 12}});'
     ' f = Construct([0],[1],[6],values);'
     ' categorized = Replace({0 0 1 1 2 2},f,"data","category");'
     f' summary = CategoryStatistics(categorized,"{op}","category","data",3);'
     ' result = Extract(summary);', expected)
    for cast in CASTS if cast not in ("short", "ushort")
    for op, expected in (
        ("accum", (6, 14, 22)),
        ("mean", (3, 7, 11)),
        ("min", (2, 6, 10)),
        ("max", (4, 8, 12)),
    )
]


# Explicit invalid-parameter contracts: verify a diagnostic rather than
# accepting an empty or silently incorrect result.
VERIFICATION_ERRORS = [
    ("reject invalid statistics input type", ' result = Statistics("not a number");', r"Statistics.*(type|data|scalar)"),
    ("reject invalid histogram outlier flag", ' result = Histogram({1 2 3},3,0,3,2);', r"Histogram.*(out|flag)"),
    ("reject invalid descending flag", ' result = Sort({3 2 1},2);', r"Sort.*(descending|flag)"),
    ("reject invalid transpose dimension", RECTANGLE + ' result = Transpose(field,{0 3});', r"Transpose.*(dimension|range)"),
    ("reject invalid reduction factor", RECTANGLE + ' result = Reduce(field,0.5);', r"Reduce.*(factor|range)"),
    ("reject nonscalar direction radius", ' result = Direction(0,0,[1 2]);', r"Direction.*(radius|scalar)"),
    ("reject invalid grayscale range", RECTANGLE + ' result = AutoGrayScale(field,range=-1);', r"AutoGrayScale.*(range|parameter)"),
    ("reject unsupported grayscale color saturation", RECTANGLE + ' result = AutoGrayScale(field,saturation=2);', r"AutoGrayScale.*(saturation|parameter)"),
]


VERIFICATION_CASES = (
    TYPED + GENERAL_READERS + NATIVE_READERS + MATH + GRID_CASES + SCIENTIFIC + SPREADSHEETS
    + VISUALIZATION + CATEGORIES
)
