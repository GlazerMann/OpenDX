# SPDX-License-Identifier: MIT
"""Rank filters, convolution, morphology and vector calculus on known data."""

from numeric_dispatch_cases import TYPES


NUMERICAL_OPERATION_CASES = []
NUMERICAL_OPERATION_ERRORS = []

# A 3 x 3 window around the center has sorted box values
# [-9, -4, 1, 2, 5, 6, 7, 8, 10] and cross values [-4, 1, 2, 8, 10].
WINDOW = (
    'field = Construct([0 0],[1 1],[3 3],'
    '{-9 1 7 -4 10 8 5 2 6});'
)
for mask, ranks in (
    ('"box"', (('"min"', -9), ('"median"', 5), ('"max"', 10), ("4", 2))),
    ('"4-connected"', (('"min"', -4), ('"median"', 2), ('"max"', 10), ("4", 8))),
    ("[[0 1 0] [0 1 0] [0 1 0]]", (('"min"', 1), ('"median"', 2), ('"max"', 10))),
):
    for rank, expected in ranks:
        NUMERICAL_OPERATION_CASES.append((
            f"rank filter {rank} with mask {mask}",
            WINDOW + f' out = Filter(field,{rank},mask={mask}); values = Extract(out);'
            ' result = Select(values,4);', (expected,),
        ))

# One identity-shaped stencil per numeric kernel type exercises the kernel
# conversion dispatch. Independently vary the field sample type for rank and
# convolution dispatch with values safe for both signed and unsigned types.
VALUES = 'f = Construct([0],[1],[5],{3 12 6 24 18});'
for kind in TYPES:
    NUMERICAL_OPERATION_CASES += [
        (f"Filter converts a {kind} kernel without changing its coefficients",
         VALUES + f' kernel = Compute("{kind}($0)",[0 2 0]);'
         ' out = Filter(f,kernel); result = Extract(out);',
         (6, 24, 12, 48, 36)),
        (f"Filter ranks a neighborhood of {kind} samples",
         VALUES + f' typed = Compute("{kind}($0)",f); out = Filter(typed,"median");'
         ' data = Extract(out); result = Select(data,{1 2 3});', (6, 12, 18)),
        (f"Filter convolves a neighborhood of {kind} samples",
         VALUES + f' typed = Compute("{kind}($0)",f); out = Filter(typed,[1 0 1]);'
         ' data = Extract(out); result = Select(data,{1 2 3});', (9, 36, 24)),
    ]

NUMERICAL_OPERATION_CASES += [
    ("Filter targets a named component without modifying data",
     VALUES + ' sample = Options({5 9 2 8 3},"dep","positions"); f = Replace(sample,f,dstname="sample");'
     ' out = Filter(f,[0 2 0],"sample"); a = Extract(out); b = Extract(out,"sample"); result = List(a,b);',
     (3, 12, 6, 24, 18, 10, 18, 4, 16, 6)),
    ("Filter accepts a three-dimensional mask on volume data",
     'f = Construct([0 0 0],[1 1 1],[3 3 3],'
     '{0 0 0 0 0 0 0 0 0 0 0 0 0 6 0 0 0 0 0 0 0 0 0 0 0 0 0});'
     ' out = Filter(f,"max",mask="6-connected"); vals = Extract(out);'
     ' result = Select(vals,{0 4 10 12 13 14 16 22 26});', (0, 6, 6, 6, 6, 6, 6, 6, 0)),
    ("Filter handles connection-dependent data on a regular line",
     'f = Construct([0],[1],[6]); data = Options({3 12 6 24 18},"dep","connections"); f = Replace(data,f);'
     ' out = Filter(f,[0 2 0]); result = Extract(out);', (6, 24, 12, 48, 36)),
]


def impulse(count, location, background=0, sample=1):
    return "{" + " ".join(str(sample if i == location else background) for i in range(count)) + "}"


for dim, mask, population in (
    (2, "4-connected", 5), (2, "8-connected", 9),
    (3, "6-connected", 7), (3, "26-connected", 27),
):
    count = 5 ** dim
    origin = "[" + " ".join(["0"] * dim) + "]"
    delta = "[" + " ".join(["1"] * dim) + "]"
    counts = "[" + " ".join(["5"] * dim) + "]"
    center = count // 2
    for operation, values, expected in (
        ("dilate", impulse(count, center), population),
        ("erode", impulse(count, center, 1, 0), count - population),
        ("open", impulse(count, center), 0),
        ("close", impulse(count, center, 1, 0), count),
    ):
        NUMERICAL_OPERATION_CASES.append((
            f"Morph {operation} on a {dim}D grid with a {mask} neighborhood",
            f'f = Construct({origin},{delta},{counts},{values});'
            f' out = Morph(f,"{operation}","{mask}"); result = Statistics(out);',
            (expected / count,),
        ))


# Position coordinates rather than grid indexes define these linear fields.
# The nonunit, unequal spacings catch derivatives in index space.
VOLUME = (
    'grid = Construct([-3 2 7],[2 3 4],[4 3 4]);'
    ' p = Extract(grid,"positions"); '
)
for label, expression, div, curl in (
    ("constant flow", "[2,-4,7]", 0, (0, 0, 0)),
    ("unequal expansion", "[2*$0.x,-3*$0.y,5*$0.z]", 4, (0, 0, 0)),
    ("rotation around x", "[0,-2*$0.z,2*$0.y]", 0, (4, 0, 0)),
    ("rotation around y", "[3*$0.z,0,-3*$0.x]", 0, (0, 6, 0)),
    ("rotation around z", "[-4*$0.y,4*$0.x,0]", 0, (0, 0, 8)),
    ("shear and expansion", "[2*$0.x+3*$0.y,4*$0.y+5*$0.z,6*$0.z+7*$0.x]", 12, (-5, -7, -3)),
):
    for treatment, pipeline in (
        ("whole grid", ""),
        ("partitioned grid", 'v = Partition(v,2,3);'),
    ):
        NUMERICAL_OPERATION_CASES.append((
            f"DivCurl measures {label} on a {treatment}",
            VOLUME + f' values = Compute("{expression}",p); v = Replace(values,grid);' + pipeline
            + ' d,c = DivCurl(v); md = Statistics(d);'
            ' cx = Compute("$0.x",c); cy = Compute("$0.y",c); cz = Compute("$0.z",c);'
            ' mx = Statistics(cx); my = Statistics(cy); mz = Statistics(cz);'
            ' result = List(md,mx,my,mz);', (div,) + curl,
        ))

for label, expression, expected in (
    ("one active axis", "2*$0.y", (0, 2, 0)),
    ("all axes with negative terms", "-2*$0.x+3*$0.y-0.5*$0.z", (-2, 3, -0.5)),
    ("constant field", "$0.x*0+13", (0, 0, 0)),
):
    NUMERICAL_OPERATION_CASES.append((
        f"Gradient differentiates {label} in physical coordinates",
        VOLUME + f' values = Compute("{expression}",p); f = Replace(values,grid);'
        ' g = Gradient(f); vals = Extract(g); result = Select(vals,{0 17 47});', expected * 3,
    ))

NUMERICAL_OPERATION_ERRORS += [
    ("Filter rejects a kernel with even dimensions",
     VALUES + 'result = Filter(f,[1 1]);', r"Filter.*odd sized"),
    ("Filter rejects multiple kernels in one input",
     VALUES + 'result = Filter(f,{[1 0 1] [1 1 1]});', r"Filter.*(items|filter)"),
    ("Filter rejects an unknown mask name",
     WINDOW + 'result = Filter(field,"median",mask="unknown");', r"Filter.*(mask|unknown)"),
    ("Filter rejects an absent component",
     VALUES + 'result = Filter(f,"box","absent");', r"Filter.*absent"),
    ("Filter rejects a nonstring component",
     VALUES + 'result = Filter(f,"box",9);', r"Filter.*component"),
    ("Morph rejects a nonstring operation",
     VALUES + 'result = Morph(f,1);', r"Morph.*operation"),
    ("Gradient rejects an unsupported method",
     VALUES + 'result = Gradient(f,"unknown");', r"Gradient.*(method|manhattan)"),
    ("DivCurl rejects an unsupported method",
     VALUES + 'result = DivCurl(f,"unknown");', r"DivCurl.*(method|manhattan)"),
    ("Equalize rejects a negative bin count",
     VALUES + 'result = Equalize(f,-1);', r"Equalize.*bins"),
    ("Equalize rejects a reversed range",
     VALUES + 'result = Equalize(f,min=20,max=5);', r"Equalize.*min"),
    ("Equalize rejects a nonhistogram input distribution",
     VALUES + 'result = Equalize(f,ihist={1 2});', r"Equalize.*ihist"),
    ("Equalize rejects a nonhistogram output distribution",
     VALUES + 'result = Equalize(f,ohist={1 2});', r"Equalize.*ohist"),
]
