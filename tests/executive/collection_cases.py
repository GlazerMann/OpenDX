# SPDX-License-Identifier: MIT
"""Tests for typed category tables, collections, and alternate I/O paths."""

from itertools import product
from struct import pack

from advanced_cases import CONST, IMAGE, LINE, POINTS, RECTANGLE, VOLUME
from numeric_dispatch_cases import TYPES
from pipeline_cases import PATH, SURFACE, general_fixture


CATEGORIES = [
    (f"categorize {kind} with sort flag {sort} verifies {component}",
     f' values = Compute("{kind}($0)",{{20 10 20 30 10}});'
     ' field = Construct([0], [1], [5], values);'
     f' cat = Categorize(field, "data", {sort}); result = Extract(cat, "{component}");',
     expected)
    for kind in TYPES if kind != "int"
    for sort, component, expected in (
        (0, "data lookup", (20, 10, 30)),
        (1, "data lookup", (10, 20, 30)),
        (0, "data", (0, 1, 0, 2, 1)),
        (1, "data", (1, 0, 1, 2, 0)),
    )
]

# Both time steps have a constant scalar signal, but different means.
SERIES = (CONST + ' higher = Compute("$0+2",field);'
          ' series = CollectSeries(field,0.25,higher,1.75);')
GROUP = CONST + ' higher = Compute("$0+2",field); group = CollectNamed(field,"low",higher,"high");'
COLLECTIONS = [
    (f"{op} retains the constant value of series member {index}",
     SERIES + f' changed = {op}(series{options}); member = Select(changed,{index});'
     ' result = Statistics(member);', (value,))
    for op, options in (("Reduce", ",2"), ("Sample", ",12"), ("Refine", ",1"))
    for index, value in ((0, 5), (1, 7))
] + [
    (f"{op} retains the constant value of named member {label}",
     GROUP + f' changed = {op}(group{options}); member = Select(changed,"{label}");'
     ' result = Statistics(member);', (value,))
    for op, options in (("Reduce", ",2"), ("Sample", ",12"), ("Refine", ",1"))
    for label, value in (("low", 5), ("high", 7))
] + [
    ("sample scattered data inside its bounding rectangle",
     POINTS + ' samples = Sample(field,8); pos = Extract(samples,"positions");'
     ' mask = Compute("($0.x>=0)&&($0.x<=2)&&($0.y>=0)&&($0.y<=2)",pos);'
     ' result = Statistics(mask);', (1,)),
    ("sample a composite field preserves constant data",
     VOLUME + ' constant = Compute("$0*0+7",field);'
     ' fine = Refine(constant,2); parts = Partition(fine,4,1);'
     ' samples = Sample(parts,32); result = Statistics(samples);', (7,)),
]


# For an impulse at index zero, all unnormalized forward FFT bins are one.
FFT = [
    (f"{rows} by {cols} FFT of origin impulse has unit real bins",
     f' field = Construct([0 0],[1 1],[{rows} {cols}],{{1.0' + ' 0' * (rows * cols - 1) + '});'
     ' f = FFT(field); bins = Extract(f); result = Compute("real($0)",bins);',
     (1,) * (rows * cols))
    for rows, cols in ((2, 8), (4, 8), (8, 4), (4, 4))
] + [
    (f"{n}-point FFT of a constant signal has zero non-DC bins",
     f' field = Construct([0],[1],[{n}],{{' + ' '.join(['2.0'] * n) + '});'
     ' f = FFT(field); bins = Extract(f); result = Compute("abs($0)",bins);',
     (2*n,) + (0,) * (n - 1))
    for n in (2, 4, 8, 16, 32)
] + [
    ("FFT of a series preserves the member's spectrum",
     ' a = Construct([0],[1],[4],{1.0 0 0 0}); b = Construct([0],[1],[4],{2.0 2 2 2});'
     ' series = CollectSeries(a,0.0,b,1.0); spectrum = FFT(series);'
     ' member = Select(spectrum,1); bins = Extract(member); result = Compute("real($0)",bins);',
     (8, 0, 0, 0)),
]

# Reconstruct two independently specified fields. Layouts that store a vector's
# components separately use one complete x column followed by the y column.
TEMPERATURE = (11, 12, 13, 21, 22, 23)
VX = (1, 2, 3, 4, 5, 6)
VY = (60, 50, 40, 30, 20, 10)
VELOCITY = tuple(value for pair in zip(VX, VY) for value in pair)


def field_fixture(layout, encoding):
    values = {
        "field": tuple(value for row in zip(TEMPERATURE, VX, VY) for value in row),
        "record": TEMPERATURE + VX + VY,
        "record-vector": TEMPERATURE + VELOCITY,
        "vector": tuple(value for pair in zip(VX, VY) for value in pair),
    }[layout]
    if encoding == "text":
        if layout == "field":
            data = "\n".join(f"{t} {x} {y}" for t, x, y in zip(TEMPERATURE, VX, VY)) + "\n"
        else:
            data = " ".join(map(str, values)) + "\n"
    else:
        data = pack(("<" if encoding.startswith("lsb") else ">") + "h" * len(values), *values)
    if layout == "vector":
        return general_fixture(data, format=encoding, fields="velocity", structure="2-vector",
                               types="short", interleaving=layout)
    return general_fixture(data, format=encoding, fields="temperature, velocity",
                           structure="scalar, 2-vector", types="short, short",
                           dependency="positions, positions", interleaving=layout)


GENERAL_ARRAYS = [
    (f"general {layout} {encoding} preserves {name}",
     f' field = Import("sample.general","{name}","general"); result = Extract(field);',
     expected, field_fixture(layout, encoding))
    for layout, encoding in product(("field", "record", "record-vector", "vector"),
                                    ("text", "lsb binary", "msb binary"))
    for name, expected in (("temperature", TEMPERATURE), ("velocity", VELOCITY))
    if layout != "vector" or name == "velocity"
]

VALIDATION = [
    (f"Verify retains data after {name}",
     setup + script + ' checked = Verify(mesh); result = Statistics(checked);', (mean,))
    for name, setup, script, mean in (
        ("constructing lines", PATH, ' mesh = path;', 2),
        ("triangulating a rectangle", RECTANGLE, ' mesh = Refine(field,"triangles");', 5),
        ("tetrahedralizing a box", VOLUME, ' mesh = Refine(field,"tetrahedra");', 4.5),
        ("partitioning a box", VOLUME, ' mesh = Partition(field,2,1);', 4.5),
        ("grouping equal fields", RECTANGLE, ' mesh = Collect(field,field);', 5),
        ("transforming a surface", SURFACE, ' mesh = Translate(field,[1 2 3]);', 5),
    )
]

IMAGES = [
    (f"quantized series member {index} retains its background color",
     SURFACE + ' cam = Camera(width=24,resolution=12,aspect=0.5,background="red");'
     ' cam2 = Camera(width=24,resolution=12,aspect=0.5,background="blue");'
     ' black = Color(field,"black");'
     ' a = Render(black,cam); b = Render(black,cam2);'
     ' series = CollectSeries(a,0.0,b,1.0); q = QuantizeImage(series,8);'
     f' f = Select(q,{index}); colors = Extract(f,"colors");'
     ' idx = Select(colors,0); palette = Extract(f,"color map"); result = Select(palette,idx);',
     expected)
    for index, expected in ((0, (1, 0, 0)), (1, (0, 0, 1)))
] + [
    (f"MIFF {component} round trip",
     IMAGE + ' WriteImage(image,"frame","miff"); restored = ReadImage("frame","miff",colortype="byte");'
     + script, expected)
    for component, script, expected in (
        ("dimensions", ' result = Inquire(restored,"positions grid counts");', (20, 40)),
        ("background pixel", ' c = Extract(restored,"colors"); result = Select(c,0);', (0, 0, 255)),
    )
]

# Delayed and eager coloring must agree after software rendering. Compare
# the entire image with an absolute residual.
DELAYED_COLORS = [
    (f"{module} delayed rendering matches eager rendering at opacity {opacity}",
     SURFACE + ' v = Extract(field); bytes = Compute("ubyte($0)",v);'
     ' typed = Replace(bytes,field);'
     f' eager = {module}(typed,opacity={opacity},delayed=0);'
     f' delayed = {module}(typed,opacity={opacity},delayed=1);'
     ' cam = Camera([1 3 0],[1 3 10],8,32,1);'
     ' a = Render(eager,cam); b = Render(delayed,cam);'
     ' c = Extract(a,"colors"); d = Extract(b,"colors");'
     ' residual = Compute("mag($0-$1)",c,d); result = Statistics(residual);', (0,))
    for module in ("AutoColor", "AutoGrayScale")
    for opacity in (0.25, 0.5, 1.0)
]

SERIALIZATION = [
    (f"DX {encoding} group export preserves {name} data association",
     RECTANGLE + ' second = Compute("$0+2",field);'
     ' group = CollectNamed(field,"first",second,"second");'
     f' Export(group,"group.dx","{encoding}"); restored = Import("group.dx",format="dx");'
     f' member = Select(restored,"{name}"); result = Extract(member);',
     tuple(value + delta for value in (0, 3, 6, 4, 7, 10)))
    for encoding in ("dx text follows", "dx lsb binary follows", "dx msb binary follows")
    for name, delta in (("first", 0), ("second", 2))
] + [
    (f"DX {encoding} series export retains {label}",
     SERIES + f' Export(series,"series.dx","{encoding}"); restored = Import("series.dx",format="dx");'
     + script, expected)
    for encoding in ("dx text follows", "dx lsb binary follows", "dx msb binary follows")
    for label, script, expected in (
        ("time positions", ' result = Inquire(restored,"series positions");', (0.25, 1.75)),
        ("second frame data", ' member = Select(restored,1); result = Statistics(member);', (7,)),
    )
]

MARKERS = [
    (f"Plot renders {marker} markers with stride {stride}",
     LINE + ' red = Color(field,"red");'
     f' marked = Options(red,"mark","{marker}","mark every",{stride},"scatter",1);'
     ' plot = Plot(marked); cam = AutoCamera(plot,resolution=80); im = Render(plot,cam);'
     ' rgb = Extract(im,"colors"); redonly = Compute("($0.x>0.5)&&($0.y<0.1)&&($0.z<0.1)",rgb);'
     ' mean,sd,var,lo,hi = Statistics(redonly); result = hi;', (1,))
    for marker, stride in product(("x", "triangle", "square", "circle", "star", "diamond", "dot"), (1, 2))
]

DESCRIBE = [
    (f"Describe {mode} accepts a {kind} without changing the input",
     setup + f' Describe(subject,"{mode}");' + check, expected)
    for mode in ("structure", "details", "render")
    for kind, setup, check, expected in (
        ("surface", SURFACE + ' subject = Color(field,"red");',
         ' result = Extract(subject);', (0, 3, 6, 4, 7, 10)),
        ("group", RECTANGLE + ' subject = CollectNamed(field,"left",field,"right");',
         ' result = Inquire(subject,"member count");', (2,)),
        ("image", IMAGE + ' subject = image;',
         ' result = Inquire(subject,"positions grid counts");', (20, 40)),
    )
]


COLLECTION_CASES = (
    CATEGORIES + COLLECTIONS + FFT + GENERAL_ARRAYS + VALIDATION + IMAGES
    + DELAYED_COLORS + SERIALIZATION + MARKERS + DESCRIBE
)
