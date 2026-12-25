# SPDX-License-Identifier: MIT
"""Executive cases for geometry, scientific transforms, rendering, and file I/O."""

LINE = 'field = Construct([0], [1], [5], {1 2 3 4 5});'
RECTANGLE = 'field = Construct([0.0 0.0], {[2.0 0.0] [0.0 3.0]}, [2 3], {0.0 3.0 6.0 4.0 7.0 10.0});'
VOLUME = ('field = Construct([0.0 0.0 0.0], {[2.0 0 0] [0 3.0 0] [0 0 4.0]},'
          ' [2 2 2], {0.0 4.0 3.0 7.0 2.0 6.0 5.0 9.0});')
POINTS = 'field = Construct({[0.0 0.0] [2.0 0.0] [0.0 2.0] [2.0 2.0]}, data={1.0 3.0 5.0 7.0});'
CONST = 'field = Construct([0 0], [1 1], [3 3], {5.0 5.0 5.0 5.0 5.0 5.0 5.0 5.0 5.0});'
VECTORS = ('field = Construct([0.0 0.0 0.0], [1.0 1.0 1.0], [2 2 2],'
           ' {[0.0 0 0] [0.0 0 3] [0.0 2 0] [0.0 2 3]'
           ' [1.0 0 0] [1.0 0 3] [1.0 2 0] [1.0 2 3]});')
SCENE = (RECTANGLE + ' colored = Color(field, "red");'
         ' camera = Camera([1 3 0], [1 3 10], 8, 40, 0.5, background="blue");')
IMAGE = SCENE + ' image = Render(colored, camera);'

GEOMETRY = [
    ("gradient on anisotropic grid", RECTANGLE + ' g = Gradient(field); result = Extract(g);',
     (2, 1) * 6),
    ("gradient of a constant field", CONST + ' g = Gradient(field); result = Extract(g);',
     (0, 0) * 9),
    ("gradient in three dimensions", VOLUME + ' g = Gradient(field); result = Extract(g);',
     (1, 1, 1) * 8),
    ("divergence of a linear vector field", VECTORS +
     ' div, curl = DivCurl(field); result = Extract(div);', (6,) * 8),
    ("curl of a diagonal vector field", VECTORS +
     ' div, curl = DivCurl(field); result = Extract(curl);', (0, 0, 0) * 8),
    ("contour lies at the requested coordinate", RECTANGLE +
     ' contour = Isosurface(field, 5); xy = Extract(contour, "positions");'
     ' error = Compute("2*$0.x+$0.y-5", xy); squared = Compute("$0*$0", error);'
     ' result = Statistics(squared);', (0,)),
    ("isosurface remains on a linear level set", VOLUME +
     ' surface = Isosurface(field, 4.5); xyz = Extract(surface, "positions");'
     ' plane = Compute("$0.x+$0.y+$0.z-4.5", xyz); squared = Compute("$0*$0", plane);'
     ' result = Statistics(squared);', (0,)),
    ("isosurface triangulates the output", VOLUME +
     ' surface = Isosurface(field, 4.5); result = Inquire(surface, "connection type");', "triangles"),
    ("isosurface normals are unit length", VOLUME +
     ' surface = Isosurface(field, 4.5); n = Extract(surface, "normals");'
     ' lengths = Compute("mag($0)", n); result = Statistics(lengths);', (1,)),
    ("measure length of a regular line", LINE + ' result = Measure(field, "length");', (4,)),
    ("measure area of an anisotropic grid", RECTANGLE + ' result = Measure(field, "area");', (12,)),
    ("measure volume of an anisotropic grid", VOLUME + ' result = Measure(field, "volume");', (24,)),
    ("measure individual regular cells", RECTANGLE +
     ' cells = Measure(field, "element"); result = Extract(cells);', (6, 6)),
    ("triangulate a quad grid", RECTANGLE +
     ' triangles = Refine(field, "triangles"); result = Inquire(triangles, "connections counts");', (4,)),
    ("triangulation preserves surface area", RECTANGLE +
     ' triangles = Refine(field, "triangles"); result = Measure(triangles, "area");', (12,)),
    ("connect four scattered points", POINTS +
     ' mesh = Connect(field); result = Inquire(mesh, "connections counts");', (2,)),
    ("connected points span the original square", POINTS +
     ' mesh = Connect(field); result = Measure(mesh, "area");', (4,)),
    ("find the grid bounding box center", RECTANGLE + ' box, result = ShowBox(field);', (1, 3, 0)),
    ("bounding box follows translation", RECTANGLE +
     ' moved = Translate(field, [4 -2 3]); box, result = ShowBox(moved);', (5, 1, 3)),
    ("bounding box follows scalar scaling", RECTANGLE +
     ' scaled = Scale(field, 2); box, result = ShowBox(scaled);', (2, 6, 0)),
    ("bounding box follows vector scaling", RECTANGLE +
     ' scaled = Scale(field, [2 3 1]); box, result = ShowBox(scaled);', (2, 9, 0)),
    ("bounding box follows rotation about z", RECTANGLE +
     ' rotated = Rotate(field, "z", 90); box, result = ShowBox(rotated);', (-3, 1, 0)),
    ("grid boundary is a set of lines", RECTANGLE +
     ' edge = ShowBoundary(field); result = Inquire(edge, "connection type");', "lines"),
    ("surface boundary has the expected perimeter", RECTANGLE +
     ' edge = ShowBoundary(field); result = Measure(edge, "length");', (16,)),
    ("show connections exposes the internal edge", RECTANGLE +
     ' edges = ShowConnections(field); result = Measure(edges, "length");', (18,)),
    ("show positions exposes every vertex", RECTANGLE +
     ' dots = ShowPositions(field); result = Inquire(dots, "positions counts");', (6,)),
    ("regular line grid centered at an offset",
     ' g = Grid([4 0 0], "line", [2 0 0], 3); result = Extract(g, "positions");', (2, 0, 0, 4, 0, 0, 6, 0, 0)),
    ("slice through the middle index along y", RECTANGLE +
     ' row = Slice(field, "y", 1); result = Extract(row);', (3, 7)),
    ("slice a 3D grid at the final z plane", VOLUME +
     ' plane = Slice(field, "z", 1); result = Extract(plane);', (4, 7, 6, 9)),
    ("slab retains the requested pair of grid planes", RECTANGLE +
     ' slab = Slab(field, "y", 1, 1); result = Extract(slab);', (3, 6, 7, 10)),
    ("stack a slice series into a grid with its original shape", VOLUME +
     ' planes = Slice(field, "z"); rebuilt = Stack(planes, "z");'
     ' result = Inquire(rebuilt, "positions grid counts");', (2, 2, 2)),
    ("refine a line with linear interpolation",
     ' field = Construct([0.0], [1.0], [5], {1.0 2.0 3.0 4.0 5.0});'
     ' refined = Refine(field, 1); result = Extract(refined);', (1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5)),
    ("refine each rectangle into four cells", RECTANGLE +
     ' refined = Refine(field, 1); result = Inquire(refined, "connections counts");', (8,)),
    ("reduce dimensions of a constant grid", CONST +
     ' reduced = Reduce(field, 2); result = Inquire(reduced, "positions grid counts");', (2, 2)),
    ("reduce preserves constant data", CONST + ' reduced = Reduce(field, 2); result = Extract(reduced);', (5,) * 4),
    ("nearest-neighbor regrid on coinciding samples", POINTS +
     ' target = Construct([0.0 0.0], [2.0 2.0], [2 2]);'
     ' filled = Regrid(field, target, 1); result = Extract(filled);', (1, 5, 3, 7)),
    ("regrid missing value beyond search radius", POINTS +
     ' target = Construct({[5.0 5.0]});'
     ' filled = Regrid(field, target, 1, 0.25, missing=-9.0); result = Extract(filled);', (-9,)),
    ("map linearly interpolates between tabulated values",
     ' table = Construct([0.0], [2.0], [3], {0.0 4.0 8.0});'
     ' result = Map({0.5 1.5 2.5}, table);', (1, 3, 5)),
    ("map a field to constant scalar data", RECTANGLE +
     ' mapped = Map(field, 11); result = Extract(mapped);', (11,) * 6),
    ("box filter preserves a constant field", CONST +
     ' filtered = Filter(field, "box"); result = Extract(filtered);', (5,) * 9),
    ("Gaussian filter preserves a constant field", CONST +
     ' filtered = Filter(field, "gaussian"); result = Extract(filtered);', (5,) * 9),
    ("Laplacian of a constant field is zero", CONST +
     ' filtered = Filter(field, "laplacian"); result = Extract(filtered);', (0,) * 9),
    ("convolution spreads a unit impulse across a 3x3 box",
     ' field = Construct([0 0], [1 1], [5 5],'
     ' {0.0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 0 0  0 0 0 0 0});'
     ' filtered = Filter(field, [[1 1 1] [1 1 1] [1 1 1]]); result = Extract(filtered);',
     (0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0)),
]

STRUCTURING = [
    ("remove a named component", RECTANGLE +
     ' stripped = Remove(field, "data"); result = Inquire(stripped, "has component", "data");', (0,)),
    ("rename data and extract the new component", RECTANGLE +
     ' renamed = Rename(field, "data", "temperature"); result = Extract(renamed, "temperature");',
     (0, 3, 6, 4, 7, 10)),
    ("replace field data with a supplied array", LINE +
     ' updated = Replace({10 20 30 40 50}, field); result = Extract(updated);', (10, 20, 30, 40, 50)),
    ("replace a component using a second field", LINE +
     ' source = Construct([0], [1], [5], {2 4 6 8 10});'
     ' updated = Replace(source, field, "data", "extra"); result = Extract(updated, "extra");',
     (2, 4, 6, 8, 10)),
    ("mark coordinates as data", RECTANGLE + ' marked = Mark(field, "positions"); result = Extract(marked);',
     (0, 0, 0, 3, 0, 6, 2, 0, 2, 3, 2, 6)),
    ("unmark restores the original data", RECTANGLE +
     ' marked = Mark(field, "positions"); restored = Unmark(marked); result = Extract(restored);',
     (0, 3, 6, 4, 7, 10)),
    ("copy container retains attributes", RECTANGLE +
     ' labeled = Options(field, "label", "measurement"); copy = CopyContainer(labeled);'
     ' result = Attribute(copy, "label");', "measurement"),
    ("named compute inputs", 'result = Compute2("speed*time", "speed", {1 3 5}, "time", 4);', (4, 12, 20)),
    ("compute preserves field topology", RECTANGLE +
     ' squared = Compute("$0*$0", field); result = Inquire(squared, "positions grid counts");', (2, 3)),
    ("compute applies pointwise operations over a field", RECTANGLE +
     ' squared = Compute("$0*$0", field); result = Extract(squared);', (0, 9, 36, 16, 49, 100)),
    ("lookup arrays use indices and the fallback value",
     'result = Lookup({2 0 1 4}, {11 22 33}, notFound=99);', (33, 11, 22, 99)),
    ("change a generic group to a series with supplied positions",
     ' group = Collect(7, 11, 13); series = ChangeGroupType(group, "series", {1.0 2.5 6.0});'
     ' result = Inquire(series, "series positions");', (1, 2.5, 6)),
    ("series selection keeps requested order",
     ' series = CollectSeries(7, 1.0, 11, 2.5, 13, 6.0); chosen = Select(series, {2 0});'
     ' first = Select(chosen, 0); second = Select(chosen, 1); result = List(first, second);', (13, 7)),
    ("append to a series at an explicit time",
     ' series = CollectSeries(7, 1.0, 11, 2.5); added = Append(series, 13, 6.0);'
     ' result = Inquire(added, "series positions");', (1, 2.5, 6)),
    ("insert a member in a generic group",
     ' group = Collect(7, 11); added = ChangeGroupMember(group, "insert", newmember=9);'
     ' result = Select(added, 2);', (9,)),
    ("insert a member before a series position",
     ' series = CollectSeries(7, 1.0, 11, 3.0);'
     ' added = ChangeGroupMember(series, "insert before", 1, 9, 2.0);'
     ' result = Inquire(added, "series positions");', (1, 2, 3)),
    ("partition a regular grid into a composite field",
     ' field = Construct([0 0], [1 1], [8 8]); split = Partition(field, 2, 1);'
     ' result = Inquire(split, "is composite field");', (1,)),
    ("partition preserves the area of the complete field",
     ' field = Construct([0 0], [1 1], [8 8]); split = Partition(field, 2, 1);'
     ' result = Measure(split, "area");', (49,)),
    ("report a nonzero field origin",
     ' field = Construct([1.0 4.0], {[2.0 0.0] [0.0 3.0]}, [2 3]);'
     ' result = Inquire(field, "origin");', (1, 4)),
    ("report anisotropic grid spacing", RECTANGLE +
     ' result = Inquire(field, "deltas");', "{[2 0] [0 3]}"),
    ("query vector rank and shape", 'rank = Inquire([1 2 3], "rank");'
     ' size = Inquire([1 2 3], "shape"); length = Select(size, 0); result = List(rank, length);', (1, 3)),
    ("inquire about field connections and regularity", RECTANGLE +
     ' quads = Inquire(field, "is connection", "quads"); regular = Inquire(field, "is regular", "positions");'
     ' result = List(quads, regular);', (1, 1)),
    ("route only to the selected outputs",
     ' first, second, third = Route({1 3}, 23); missing = Inquire(second, "is null");'
     ' result = List(first, third, missing);', (23, 23, 1)),
    ("set invalid positions without culling", LINE +
     ' kept = Include(field, 2, 4, cull=0); result = Extract(kept, "invalid positions");', (1, 0, 0, 0, 1)),
]

RENDERING = [
    ("convert HSV primary colors to RGB",
     'result = Convert({[0.0 1 1] [0.33333333 1 1] [0.66666667 1 1]}, "hsv", "rgb");',
     (1, 0, 0, 0, 1, 0, 0, 0, 1)),
    ("convert RGB primaries to HSV",
     'result = Convert({[1.0 0 0] [0.0 1 0] [0.0 0 1]}, "rgb", "hsv");',
     (0, 1, 1, 1 / 3, 1, 1, 2 / 3, 1, 1)),
    ("convert achromatic RGB without saturation",
     'result = Convert([0.25 0.25 0.25], "rgb", "hsv");', (0, 0, 0.25)),
    ("color field with a named constant color", RECTANGLE +
     ' colored = Color(field, "red"); result = Extract(colored, "colors");', (1, 0, 0) * 6),
    ("color field with fractional opacity", RECTANGLE +
     ' colored = Color(field, [0.2 0.4 0.8], 0.25); result = Extract(colored, "opacities");', (0.25,) * 6),
    ("color only the front faces", RECTANGLE +
     ' colored = Color(field, "red", component="front colors");'
     ' front = Inquire(colored, "has component", "front colors");'
     ' back = Inquire(colored, "has component", "back colors"); result = List(front, back);', (1, 0)),
    ("automatic grayscale maps the endpoints to black and white", RECTANGLE +
     ' gray = AutoGrayScale(field); colors = Extract(gray, "colors");'
     ' first = Select(colors, 0); last = Select(colors, 5); result = List(first, last);', (0, 0, 0, 1, 1, 1)),
    ("camera resolution and aspect determine output dimensions", IMAGE +
     ' result = Inquire(image, "positions grid counts");', (20, 40)),
    ("software render returns an image", IMAGE + ' result = Inquire(image, "is image");', (1,)),
    ("software render shows the camera background at the corner", IMAGE +
     ' colors = Extract(image, "colors"); result = Select(colors, 0);', (0, 0, 1)),
    ("software render shows the red field at the center", IMAGE +
     ' colors = Extract(image, "colors"); result = Select(colors, 420);', (1, 0, 0)),
    ("reorient transposes a non-square image", IMAGE +
     ' turned = Reorient(image, 1); result = Inquire(turned, "positions grid counts");', (40, 20)),
    ("RGB image file round trip preserves resolution", IMAGE +
     ' WriteImage(image, "frame", "rgb"); copy = ReadImage("frame", "rgb");'
     ' result = Inquire(copy, "positions grid counts");', (20, 40)),
    ("planar RGB image round trip preserves a background pixel", IMAGE +
     ' WriteImage(image, "frame", "r+g+b"); copy = ReadImage("frame", "r+g+b", colortype="byte");'
     ' colors = Extract(copy, "colors"); result = Select(colors, 0);', (0, 0, 255)),
    ("orthographic camera reports its supplied width", SCENE + ' result = Inquire(camera, "camera width");', (8,)),
    ("perspective camera reports its projection type",
     ' camera = Camera(perspective=1, angle=45); result = Inquire(camera, "is camera perspective");', (1,)),
    ("camera background accepts fractional RGB",
     ' camera = Camera(background=[0.125 0.25 0.5]); result = Inquire(camera, "camera background");', (0.125, 0.25, 0.5)),
    ("spherical direction at the north pole", 'result = Direction(0, 90, 2);', (0, 2, 0)),
]

FOURIER = [
    ("DFT of an impulse has unit magnitude at every frequency",
     ' field = Construct([0], [1], [4], {1.0 0 0 0}); transformed = DFT(field);'
     ' bins = Extract(transformed); result = Compute("abs($0)", bins);', (1, 1, 1, 1)),
    ("DFT of a constant signal has only a DC component",
     ' field = Construct([0], [1], [4], {3.0 3 3 3}); transformed = DFT(field);'
     ' bins = Extract(transformed); result = Compute("abs($0)", bins);', (12, 0, 0, 0)),
    ("FFT handles an alternating input at the Nyquist frequency",
     ' field = Construct([0], [1], [4], {2.0 -2 2 -2}); transformed = FFT(field);'
     ' bins = Extract(transformed); result = Compute("abs($0)", bins);', (0, 0, 8, 0)),
    ("inverse FFT recovers the original signal",
     ' field = Construct([0], [1], [4], {2.0 -1 3 0}); transformed = FFT(field);'
     ' restored = FFT(transformed, "inverse"); bins = Extract(restored); result = Compute("real($0)", bins);', (2, -1, 3, 0)),
    ("DFT accepts non-power-of-two length",
     ' field = Construct([0], [1], [3], {2.0 0 0}); transformed = DFT(field);'
     ' bins = Extract(transformed); result = Compute("abs($0)", bins);', (2, 2, 2)),
    ("order-two spline interpolates along a straight line",
     ' points = BSpline({0.0 4 8}, 5, 2); coordinates = Compute("$0.x", points);'
     ' result = Compute("abs($0-$1)<0.001", coordinates, {0 2 4 6 8});', (1,) * 5),
]

TABLE = {"table.csv": "station,temp,height\nA,12.5,10\nB,14.0,20\nC,13.5,30\nD,16.0,40\n"}
IMPORTS = [
    ("spreadsheet returns a named numeric column",
     ' field = ImportSpreadsheet("table.csv", ",", labelline=1); result = Extract(field, "temp");',
     (12.5, 14, 13.5, 16), TABLE),
    ("spreadsheet imports a named string column",
     ' field = ImportSpreadsheet("table.csv", ",", labelline=1); names = Extract(field, "station");'
     ' result = Select(names, 1);', "B", TABLE),
    ("spreadsheet selects one labeled column",
     ' field, labels = ImportSpreadsheet("table.csv", ",", columnname="height", labelline=1);'
     ' result = Extract(field, "height");', (10, 20, 30, 40), TABLE),
    ("spreadsheet returns the header labels in order",
     ' field, labels = ImportSpreadsheet("table.csv", ",", labelline=1); result = Select(labels, 1);',
     "temp", TABLE),
    ("spreadsheet respects record stride",
     ' field = ImportSpreadsheet("table.csv", ",", labelline=1, start=1, end=3, delta=2);'
     ' result = Extract(field, "height");', (20, 40), TABLE),
    ("spreadsheet categorizes a string column",
     ' field = ImportSpreadsheet("table.csv", ",", labelline=1, categorize="station");'
     ' result = Extract(field, "station");', (0, 1, 2, 3), TABLE),
    ("round trip a named field in a native DX group", LINE +
     ' group = CollectNamed(field, "curve", field, "duplicate"); Export(group, "group.dx", "dx text follows");'
     ' again = Import("group.dx", format="dx"); curve = Select(again, "curve"); result = Extract(curve);', (1, 2, 3, 4, 5)),
    ("round trip preserves component attributes", RECTANGLE +
     ' labeled = Options(field, "label", "sample"); Export(labeled, "attr.dx", "dx text follows");'
     ' copy = Import("attr.dx", format="dx"); result = Attribute(copy, "label");', "sample"),
]

ADVANCED_ERRORS = [
    ("reject an invalid camera projection flag", 'result = Camera(perspective=2);', r"Camera.*perspective"),
    ("reject unsupported color space", 'result = Convert([1.0 0 0], "rgb", "xyz");', r"Convert.*(xyz|outcolorspace|color)"),
    ("reject unknown field filter", CONST + ' result = Filter(field, "no filter");', r"Filter.*(filter|name)"),
    ("reject unknown measure", RECTANGLE + ' result = Measure(field, "speed");', r"Measure.*(speed|what|type|measure)"),
    ("reject negative refinement level", LINE + ' result = Refine(field, -1);', r"Refine.*level"),
    ("reject an out-of-bounds slice", RECTANGLE + ' result = Slice(field, "y", 3);', r"Slice.*(position|range)"),
    ("reject incompatible replacement data", LINE + ' result = Replace({1 2}, field);', r"Replace.*2 elements.*5 elements"),
    ("reject zero-sized histogram bins", 'result = Histogram({1 2 3}, 0);', r"Histogram.*bin"),
    ("reject a negative color opacity", RECTANGLE + ' result = Color(field, "red", -0.5);', r"Color.*opacity"),
    ("reject nonexistent spreadsheet column",
     'result = ImportSpreadsheet("table.csv", ",", columnname="unknown", labelline=1);',
     r"ImportSpreadsheet.*(unknown|column)", TABLE),
]

ADVANCED = GEOMETRY + STRUCTURING + RENDERING + FOURIER + IMPORTS
