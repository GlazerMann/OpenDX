# SPDX-License-Identifier: MIT
"""Regression cases for data analysis, mesh operations, and interchange."""

from advanced_cases import IMAGE, LINE, RECTANGLE, VOLUME
from pipeline_cases import SURFACE, general_fixture


CATEGORICAL = (
    ' field = Construct([0], [1], [6], {2.0 4.0 -3.0 3.0 9.0 5.0});'
    ' labeled = Replace({0 0 1 1 1 2}, field, "data", "category");'
)
CATEGORY_RESULTS = {
    "count": (2, 3, 1, 0),
    "mean": (3, 3, 5, 0),
    "sd": (2**0.5, 6, 0, 0),
    "var": (2, 36, 0, 0),
    "min": (2, -3, 5),
    "max": (4, 9, 5),
    "accum": (6, 9, 5, 0),
}

STATISTICS = [
    (f"categorical {operation} with repeated and singleton categories",
     CATEGORICAL + f' summary = CategoryStatistics(labeled, "{operation}", "category", "data", {len(expected)});'
     ' result = Extract(summary);', expected)
    for operation, expected in CATEGORY_RESULTS.items()
] + [
    ("category indices can use unsigned bytes", CATEGORICAL +
     ' keys = Compute("ubyte($0)", {0 0 1 1 1 2});'
     ' typed = Replace(keys, labeled, "data", "category");'
     ' summary = CategoryStatistics(typed, "accum", "category", "data", 3); result = Extract(summary);',
     (6, 9, 5)),
    ("mean of vector samples uses their magnitudes",
     ' result = Statistics({[3 4] [0 10] [0 0]});', (5,)),
    ("statistics over a named group include all its samples",
     ' a = Construct([0], [1], [2], {1 2}); b = Construct([0], [1], [3], {3 4 10});'
     ' group = CollectNamed(a, "a", b, "b"); result = Statistics(group);', (4,)),
    ("statistics ignore invalid positions", LINE +
     ' selected = Include(field, 2, 4, cull=0); result = Statistics(selected);', (3,)),
    ("minimum and maximum ignore invalid endpoints", LINE +
     ' selected = Include(field, 2, 4, cull=0); mean, sd, var, lo, hi = Statistics(selected);'
     ' result = List(lo, hi);', (2, 4)),
    ("sort preserves the association of field data and coordinates", RECTANGLE +
     ' descending = Sort(field, 1); values = Extract(descending); positions = Extract(descending, "positions");'
     ' first = Select(positions, 0); value = Select(values, 0);'
     ' result = Compute("$0.x==2 && $0.y==6 && $1==10", first, value);', (1,)),
    ("string lookup matches case-insensitively", LINE +
     ' keys = Replace({"Low" "Mid" "High" "Other" "Last"}, field, "data", "key");'
     ' result = Lookup({"mid" "HIGH" "missing"}, keys, lookup="key", ignore="case", notFound=-1);',
     (2, 3, -1)),
    ("string lookup ignores punctuation and whitespace", LINE +
     ' table = Replace({"A B" "x-y" "cd" "de" "ef"}, field, "data", "key");'
     ' result = Lookup({"AB" "xy"}, table, lookup="key", ignore={"space" "punctuation"});', (1, 2)),
    ("string lookup can return string values", LINE +
     ' keys = Replace({"one" "two" "three" "four" "five"}, field, "data", "key");'
     ' table = Replace({"a" "b" "c" "d" "e"}, keys, "data", "letter");'
     ' letters = Lookup({"four" "one"}, table, lookup="key", value="letter");'
     ' result = Select(letters, 0);', "d"),
]

MATH = [
    ("complex multiplication retains the imaginary component",
     ' result = Compute("imag(complex(2,3)*complex(4,-5))");', (2,)),
    ("complex division produces the expected real and imaginary parts",
     ' result = Compute("z=complex(4.0,2)/complex(1.0,-1);[real(z),imag(z)]");', (1, 3)),
    ("quaternion component access returns each signed coefficient",
     ' result = Compute("q=quaternion(1,-2,3,-4);[real(q),imagi(q),imagj(q),imagk(q)]");',
     (1, -2, 3, -4)),
    ("complex scalar magnitude follows Euclidean norm", ' result = Compute("abs(complex(-3,4))");', (5,)),
    ("negative real complex argument lies on the negative real axis",
     ' phase = Compute("arg(complex(-1.0, 0.0))"); result = Compute("abs(abs($0)-3.14159265)<0.00001", phase);',
     (1,)),
    ("expression variables can hold an intermediate vector",
     ' result = Compute("v=[2,3,7];v.y+v.z");', (10,)),
    ("vector norm applies pointwise to lists of vectors",
     ' result = Compute("mag($0)", {[3 4 0] [8 0 6] [0 0 0]});', (5, 10, 0)),
    ("double precision survives a cancellation that rounds in single precision",
     ' result = Compute("(double(16777216)+double(1))-double(16777216)");', (1,)),
    ("format combines character and padded integer substitutions",
     ' result = Format("%c:%05d", 65, 7);', "A:00007"),
    ("parse decodes hexadecimal and octal integers",
     ' a,b = Parse("ff:10", "%x:%o"); result = List(a,b);', (255, 8)),
    ("parse a fixed-width integer followed by a signed integer",
     ' left, right = Parse("12-34", "%2d%d"); result = List(left, right);', (12, -34)),
    ("2D Fourier transform of a constant array has only a DC term",
     ' field = Construct([0 0], [1 1], [2 4], {2.0 2 2 2 2 2 2 2});'
     ' transformed = FFT(field); values = Extract(transformed); result = Compute("abs($0)", values);',
     (16, 0, 0, 0, 0, 0, 0, 0)),
    ("2D inverse Fourier transform recovers a nonuniform signal",
     ' field = Construct([0 0], [1 1], [2 4], {1.0 2 3 4 -1 -2 -3 -4});'
     ' transformed = FFT(field); restored = FFT(transformed, "inverse");'
     ' values = Extract(restored); result = Compute("real($0)", values);', (1, 2, 3, 4, -1, -2, -3, -4)),
    ("centered 2D transform moves the DC term to the middle",
     ' field = Construct([0 0], [1 1], [2 4], {2.0 2 2 2 2 2 2 2});'
     ' transformed = FFT(field, center=1); values = Extract(transformed); result = Compute("abs($0)", values);',
     (0, 0, 0, 0, 0, 0, 16, 0)),
]

TETRAHEDRA = VOLUME + ' tetra = Refine(field, "tetrahedra");'
MESH = [
    ("tetrahedral conversion preserves the volume of a box", TETRAHEDRA +
     ' result = Measure(tetra, "volume");', (24,)),
    ("tetrahedral conversion produces nonzero cell volumes", TETRAHEDRA +
     ' cells = Measure(tetra, "element"); data = Extract(cells); mean, sd, var, lo, hi = Statistics(data);'
     ' result = Compute("$0>0", lo);', (1,)),
    ("individual tetrahedral cell volumes sum to the original volume", TETRAHEDRA +
     ' cells = Measure(tetra, "element"); data = Extract(cells); n = Inquire(data, "items");'
     ' mean = Statistics(data); result = Compute("$0*$1", n, mean);', (24,)),
    ("tetrahedral refinement preserves enclosed volume", TETRAHEDRA +
     ' fine = Refine(tetra, 1); result = Measure(fine, "volume");', (24,)),
    ("tetrahedral refinement increases the number of elements", TETRAHEDRA +
     ' fine = Refine(tetra, 1); old = Inquire(tetra, "connections counts");'
     ' new = Inquire(fine, "connections counts"); result = Compute("$1>$0", old, new);', (1,)),
    ("tetrahedral interpolation retains a linear gradient", TETRAHEDRA +
     ' field2 = Gradient(tetra); gradients = Extract(field2);'
     ' bad = Compute("mag($0-[1,1,1])", gradients); result = Statistics(bad);', (0,)),
    ("tetrahedral box boundary retains the analytic surface area", TETRAHEDRA +
     ' edge = ShowBoundary(tetra); result = Measure(edge, "area");', (52,)),
    ("tetrahedral samples interpolate the analytic scalar solution", TETRAHEDRA +
     ' sampled = Sample(tetra, 25); p = Extract(sampled, "positions"); v = Extract(sampled);'
     ' error = Compute("abs($0.x+$0.y+$0.z-$1)", p, v); result = Statistics(error);', (0,)),
    ("tetrahedral plane cut preserves its linear data", TETRAHEDRA +
     ' cut = MapToPlane(tetra, [1 1 2], [0 0 1]); pos = Extract(cut, "positions"); data = Extract(cut);'
     ' error = Compute("abs($0.x+$0.y+2-$1)", pos, data); result = Statistics(error);', (0,)),
    ("partition followed by statistics counts each point once",
     ' grid = Construct([0 0], [1 1], [5 5]); pos = Extract(grid, "positions");'
     ' values = Compute("$0.x+2*$0.y", pos); field = Replace(values, grid);'
     ' parts = Partition(field, 4, 1); result = Statistics(parts);', (6,)),
    ("post on a triangulated field keeps data attached to each face", SURFACE +
     ' triangles = Refine(field, "triangles"); cells = Post(triangles, "connections");'
     ' result = Inquire(cells, "is data dependent", "connections");', (1,)),
    ("slab preserves its requested starting positions", VOLUME +
     ' slab = Slab(field, "z", 0, 1); p = Extract(slab, "positions"); result = Select(p, 1);', (0, 0, 4)),
    ("multiple slabs keep their series ordering", RECTANGLE +
     ' series = Slab(field, "y", {0 1}, 1); last = Select(series, 1); result = Extract(last);', (3, 6, 7, 10)),
    ("slice can select nonadjacent planes from a field",
     ' grid = Construct([0 0], [1 1], [2 4], {0 1 2 3 4 5 6 7});'
     ' series = Slice(grid, "y", {0 3}); plane = Select(series, 1); result = Extract(plane);', (3, 7)),
    ("reverse transposition preserves the original coordinate array", SURFACE +
     ' a = Transpose(field, {2 0 1}); b = Transpose(a, {1 2 0});'
     ' first = Extract(field, "positions"); last = Extract(b, "positions");'
     ' diff = Compute("mag($1-$0)", first, last); result = Statistics(diff);', (0,)),
    ("connected boundary is unchanged by a reflected axis", SURFACE +
     ' reflected = Scale(field, [-1 1 1]); geometry = Inquire(reflected, "apply transform");'
     ' edge = ShowBoundary(geometry); result = Measure(edge, "length");', (16,)),
    ("general affine transform moves grid coordinates as specified", RECTANGLE +
     ' shifted = Transform(field, [[1 0 0] [0 1 0] [0 0 1] [4 -2 3]]);'
     ' box, result = ShowBox(shifted);', (5, 1, 3)),
    ("clipping plane carries the original object", SURFACE +
     ' clipped = ClipPlane(field, [1 0 0], [1 0 0]); original = Inquire(clipped, "clipped object");'
     ' result = Measure(original, "area");', (12,)),
    ("clipping box returns a clipping volume", SURFACE +
     ' clipped = ClipBox(field, {[0 0 -1] [1 3 1]}); box = Inquire(clipped, "clipping object");'
     ' center, result = ShowBox(box);', (0.5, 1.5, 0)),
]

CAMERA = 'camera = Camera([0 0 0], [0 0 10], 20, 40, 0.5, background="blue");'
VISUAL = [
    ("update camera copies the original projection defaults", CAMERA +
     ' newer = UpdateCamera(camera, resolution=80); width = Inquire(newer, "camera width");'
     ' aspect = Inquire(newer, "camera aspect"); result = List(width, aspect);', (20, 0.5)),
    ("update camera leaves the original resolution intact", CAMERA +
     ' newer = UpdateCamera(camera, resolution=80); a = Inquire(camera, "camera resolution");'
     ' b = Inquire(newer, "camera resolution"); result = List(a,b);', (40, 80)),
    ("update camera changes both projection and view angle", CAMERA +
     ' newer = UpdateCamera(camera, perspective=1, angle=45);'
     ' perspective = Inquire(newer, "is camera perspective"); angle = Inquire(newer, "camera angle");'
     ' result = List(perspective, angle);', (1, 45)),
    ("update camera accepts a new background independently of camera position", CAMERA +
     ' newer = UpdateCamera(camera, background="green"); result = Inquire(newer, "camera background");',
     (0, 1, 0)),
    ("visual object lays out a group and yields renderable geometry",
     ' values = CollectNamed({1 2 3}, "numbers", "text", "label"); view = VisualObject(values, "h");'
     ' camera = AutoCamera(view, resolution=32); image = Render(view, camera); result = Inquire(image, "is image");',
     (1,)),
    ("visual object expands a nested group in vertical layout", RECTANGLE +
     ' group = CollectNamed(field, "field", 10, "scalar"); outer = Collect(group, group);'
     ' view = VisualObject(outer, "v"); box, center = ShowBox(view); result = Inquire(box, "is empty");',
     (0,)),
    ("grayscale adjustment preserves configured endpoint intensity", RECTANGLE +
     ' gray = AutoGrayScale(field, start=0.25, range=0.5); colors = Extract(gray, "colors");'
     ' a = Select(colors,0); b=Select(colors,5); result = List(a,b);',
     (0.25, 0.25, 0.25, 0.75, 0.75, 0.75)),
    ("grayscale opacity is applied uniformly", RECTANGLE +
     ' gray = AutoGrayScale(field, opacity=0.25); opacity = Extract(gray, "opacities");'
     ' result = Statistics(opacity);', (0.25,)),
    ("colormap interpolates constant hue and value controls",
     ' map, opacity = Colormap({[0 0] [1 0]}, {[0 1] [1 1]}, {[0 1] [1 1]},'
     ' {[0 0] [1 1]}, "map", min=0.0, max=1.0, minmax={0.0 1.0});'
     ' result = Extract(map);', (1, 0, 0, 1, 0, 0)),
    ("colormap retains opacity endpoints",
     ' map, opacity = Colormap({[0 0] [1 0]}, {[0 1] [1 1]}, {[0 1] [1 1]},'
     ' {[0 0.25] [1 0.75]}, "map", min=0.0, max=1.0, minmax={0.0 1.0});'
     ' result = Extract(opacity);', (0.25, 0.75)),
    ("colormap rescales the control positions to the requested range",
     ' map, opacity = Colormap({[0 0] [1 0]}, {[0 1] [1 1]}, {[0 1] [1 1]},'
     ' {[0 0.25] [1 0.75]}, "map", min=-2.0, max=6.0, minmax={0.0 1.0});'
     ' result = Extract(map, "positions");', (-2, 6)),
]

# A non-square image with six distinct pixels detects reflection and rotation
# errors that dimensions or an image with a symmetric background would miss.
PIXELS = (10, 20, 30, 40, 50, 60)
RGB_FIXTURE = {"pixels.rgb": bytes(value for pixel in PIXELS for value in (pixel, 0, 0))}
READ = ' image = ReadImage("pixels.rgb", "rgb", width=3, height=2, colortype="byte");'
# The raw RGB file lists the top row first. The executive's default grid
# enumerates the bottom row first. All eight layout codes have distinct output.
ORIENTATIONS = [
    (40, 50, 60, 10, 20, 30),
    (60, 30, 50, 20, 40, 10),
    (30, 20, 10, 60, 50, 40),
    (10, 40, 20, 50, 30, 60),
    (60, 50, 40, 30, 20, 10),
    (30, 60, 20, 50, 10, 40),
    (10, 20, 30, 40, 50, 60),
    (40, 10, 50, 20, 60, 30),
]

IO = [
    (f"reorient layout {code} preserves expected pixel order",
     READ + f' transformed = Reorient(image, {code}); result = Extract(transformed, "colors");',
     tuple(value for pixel in expected for value in (pixel, 0, 0)), RGB_FIXTURE)
    for code, expected in enumerate(ORIENTATIONS)
] + [
    ("RGB import normalizes byte values when float colors are requested",
     ' image = ReadImage("one.rgb", "rgb", width=1, height=1, colortype="float"); result = Extract(image, "colors");',
     (1, 0, 128 / 255), {"one.rgb": bytes([255, 0, 128])}),
    ("native binary export recognizes its own file type", RECTANGLE +
     ' Export(field, "sample.bin", "bin"); field2 = Import("sample.bin"); result = Extract(field2);',
     (0, 3, 6, 4, 7, 10)),
    ("multifield native DX round trip preserves named parts and attributes", RECTANGLE +
     ' named = Options(field, "units", "kelvin"); group = CollectNamed(field, "raw", named, "labeled");'
     ' Export(group, "test.dx", "dx binary follows"); restored = Import("test.dx");'
     ' part = Select(restored, "labeled"); result = Attribute(part, "units");', "kelvin"),
    ("native DX round trip retains nonuniform series positions", RECTANGLE +
     ' series = CollectSeries(field, 1.25, field, 7.5); Export(series, "frames.dx", "dx text follows");'
     ' restored = Import("frames.dx"); result = Inquire(restored, "series positions");', (1.25, 7.5)),
    ("array export writes tab-delimited vector components",
     ' Export({[12 34] [56 78]}, "array.tsv", "array tabbed"); result = 1;', (1,), {},
     {"array.tsv": (None, b"12\t34", b"56\t78")}),
    ("array export quotes strings containing spaces",
     ' Export({"north hall" "south wing"}, "strings.txt", "array quotes"); result = 1;', (1,), {},
     {"strings.txt": (None, b' "north hall"', b'"south wing"')}),
    ("array export headers identify object layout", RECTANGLE +
     ' Export(field, "field.tsv", "array headers tabbed"); result = 1;', (1,), {},
     {"field.tsv": (None, b"dimensions = 2 3", b"positions")}),
    ("general importer honors compact three-dimensional spacing",
     ' field = Import("sample.general", format="general"); result = Inquire(field, "positions grid counts");',
     (2, 2, 2), {"sample.general": (
         "file = sample.dat\ngrid = 2 x 2 x 2\nformat = text\npositions = 1, 2, 3, 4, 5, 6\nend\n"
     ), "sample.dat": "0 1 2 3 4 5 6 7\n"}),
    ("general importer decodes three vertices with prescribed locations",
     ' field = Import("sample.general", format="general"); result = Extract(field, "positions");', (0, 0, 2, 0, 0, 4),
     {"sample.general": ("file = sample.dat\npoints = 3\nformat = text\ninterleaving = record-vector\n"
                         "field = locations, data\nstructure = 2-vector, scalar\nend\n"),
      "sample.dat": "0 0 2 0 0 4\n11 17 19\n"}),
    ("general importer skips a header in a text data file",
     ' field = Import("sample.general", format="general"); result = Extract(field);', (1, 2, 3, 4, 5, 6),
     {**general_fixture("header\n1 2 3 4 5 6\n"), "sample.general": (
         "file = sample.dat\ngrid = 2 x 3\nformat = text\nheader = lines 1\nend\n"
     )}),
    ("spreadsheet skips preamble and reads a later label line",
     ' field = ImportSpreadsheet("table.csv", ",", headerlines=1, labelline=2); result = Extract(field, "pressure");',
     (10, 20), {"table.csv": "preamble\ntime,pressure\n0,10\n1,20\n"}),
    ("image series round trip selects the second frame by its distinct background", IMAGE +
     ' camera2 = UpdateCamera(camera, background="green"); second = Render(colored, camera2);'
     ' series = CollectSeries(image, 1.0, second, 2.0); WriteImage(series, "movie", "rgb");'
     ' frame = ReadImage("movie", "rgb", start=1, end=1, colortype="byte");'
     ' colors = Extract(frame, "colors"); result = Select(colors, 0);', (0, 255, 0)),
]

ANALYSIS_ERRORS = [
    ("reject unknown categorical statistic", CATEGORICAL +
     ' result = CategoryStatistics(labeled, "median", "category");', r"CategoryStatistics.*(median|operation|unsupported)"),
    ("reject incompatible category component type", CATEGORICAL +
     ' typed = Replace({"a" "a" "b" "b" "b" "c"}, labeled, "data", "category");'
     ' result = CategoryStatistics(typed, "mean", "category");', r"CategoryStatistics.*(integer|category)"),
    ("reject a camera projection update with zero resolution", CAMERA +
     ' result = UpdateCamera(camera, resolution=0);', r"UpdateCamera.*resolution"),
    ("reject groups as categorical statistic input", CATEGORICAL +
     ' group = Collect(labeled, labeled); result = CategoryStatistics(group, "mean", "category");',
     r"CategoryStatistics.*must be Field"),
    ("reject unsupported image orientation", READ + ' result = Reorient(image, 8);',
     r"Reorient.*(how|orientation|between)", RGB_FIXTURE),
    ("reject an FFT axis with a non-power-of-two size",
     ' field = Construct([0 0], [1 1], [2 3], {1.0 2 3 4 5 6}); result = FFT(field);',
     r"FFT.*(power|dimension)"),
    ("reject nonpositive slab thickness for a grid", VOLUME +
     ' result = Slab(field, "z", 0, -1);', r"Slab.*thickness"),
]


ANALYSIS = STATISTICS + MATH + MESH + VISUAL + IO
