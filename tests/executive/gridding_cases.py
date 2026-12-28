# SPDX-License-Identifier: MIT
"""Gridding scattered points, partitioned data and spreadsheet import."""

# Four unit-square corners holding 1, 2, 3 and 4, in the order of a 2 x 2 grid.
SCATTER = 'points = Construct({[0 0] [0 1] [1 0] [1 1]}, data={1 2 3 4}); '
TARGET = 'target = Construct([0 0], [1 1], [2 2]); '

# A 5 x 9 grid holding 2x + 3y, large enough to split into several parts.
VALUES = [2 * x + 3 * y for x in range(5) for y in range(9)]
RAMP = ('field = Construct([0 0], [1 1], [5 9], {' + " ".join(map(str, VALUES)) + '});'
        ' parts = Partition(field, 4, 2); ')

GRIDDING_CASES = [
    ("regrid onto coincident points", SCATTER + TARGET
     + 'gridded = Regrid(points, target); result = Extract(gridded);', (1, 2, 3, 4)),
    ("autogrid keeps values at the data points", SCATTER
     + 'gridded = AutoGrid(points); mean, sd, var, low, high = Statistics(gridded);'
     ' result = List(low, high);', (1, 4)),
    ("connect triangulates the unit square", SCATTER
     + 'mesh = Connect(points); result = Measure(mesh, "area");', (1,)),
    ("connected points interpolate linearly", SCATTER
     + 'mesh = Connect(points); mapped = Map({[0.25 0.5] [0.75 0.25]}, mesh);'
     ' result = Extract(mapped);', (2, 3)),
    ("partitioning preserves the mean", RAMP + 'result = Statistics(parts);',
     (sum(VALUES) / len(VALUES),)),
    ("partitioning preserves the measured area", RAMP + 'result = Measure(parts, "area");', (32,)),
    ("partitioning preserves interpolation", RAMP
     + 'mapped = Map({[0.5 0.5] [2.5 4.5] [3.5 7.5]}, parts); result = Extract(mapped);', (3, 19, 30)),
    ("partitioned gradient is uniform", RAMP
     + 'slope = Gradient(parts); x = Compute("$0.x", slope); y = Compute("$0.y", slope);'
     ' mx = Statistics(x); my = Statistics(y); result = List(mx, my);', (2, 3)),
    ("isosurface of partitioned data has the expected length", RAMP
     + 'line = Isosurface(parts, 12.0); result = Measure(line, "length");', (4.807402,)),
    ("refining partitioned data keeps the range", RAMP
     + 'fine = Refine(parts, 1); mean, sd, var, low, high = Statistics(fine);'
     ' result = List(low, high);', (0, 32)),
    ("spreadsheet columns and labels",
     'table, labels = ImportSpreadsheet("sheet.csv", delimiter=",", labelline=1);'
     ' result = Extract(table, "count");', (7, 11, 13),
     {"sheet.csv": "count,mass\n7,0.5\n11,1.5\n13,2.5\n"}),
    ("spreadsheet skips leading header lines",
     'table = ImportSpreadsheet("sheet.csv", delimiter=",", headerlines=2, labelline=3);'
     ' result = Extract(table, "mass");', (0.5, 1.5),
     {"sheet.csv": "title\nunits\ncount,mass\n7,0.5\n11,1.5\n"}),
    ("spreadsheet row range and stride",
     'table = ImportSpreadsheet("sheet.csv", delimiter=",", labelline=1,'
     ' start=1, end=5, delta=2); result = Extract(table, "n");', (20, 40, 60),
     {"sheet.csv": "n\n10\n20\n30\n40\n50\n60\n"}),
    ("spreadsheet tab delimiter",
     'table = ImportSpreadsheet("sheet.tsv", delimiter="\\t", labelline=1);'
     ' result = Extract(table, "b");', (2, 4), {"sheet.tsv": "a\tb\n1\t2\n3\t4\n"}),
]
