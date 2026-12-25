# SPDX-License-Identifier: MIT
"""Executive cases for visualization pipelines, interactors, and interchange."""

from struct import pack

from advanced_cases import IMAGE, LINE, POINTS, RECTANGLE, VOLUME


FLOW = ('field = Construct([0.0 0.0 0.0], [1.0 1.0 1.0], [2 2 2],'
        ' {[1.0 0 0] [1.0 0 0] [1.0 0 0] [1.0 0 0]'
        ' [1.0 0 0] [1.0 0 0] [1.0 0 0] [1.0 0 0]});')
STREAM = FLOW + ' lines = Streamline(field, [0.25 0.5 0.5], head=0.5); traced = Select(lines, 0);'
SURFACE = ('field = Construct([0.0 0.0 0.0], {[2.0 0 0] [0 3.0 0] [0 0 1.0]},'
           ' [2 3 1], {0.0 3.0 6.0 4.0 7.0 10.0});')
COLORED = SURFACE + ' colored = Color(field, "green");'
PATH = ('path = Construct([0.0 0.0 0.0], {[1.0 0 0] [0 1.0 0] [0 0 1.0]}, [3 1 1], {1.0 2.0 3.0});'
        ' colored = Color(path, "green");')
SECOND_IMAGE = ('camera2 = Camera(resolution=40, aspect=0.5, background="green");'
                ' bluefield = Color(field, "blue"); second = Render(bluefield, camera2);')
IMPULSE = ('field = Construct([0 0], [1 1], [5 5],'
           ' {0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 0 0  0 0 0 0 0});')
BLOCK = ('field = Construct([0 0], [1 1], [5 5],'
         ' {0 0 0 0 0  0 1 1 1 0  0 1 1 1 0  0 1 1 1 0  0 0 0 0 0});')

SCIENTIFIC = [
    ("sample a regular line within its bounds", LINE +
     ' sampled = Sample(field, 8); pos = Extract(sampled, "positions");'
     ' mask = Compute("($0.x>=0) && ($0.x<=4)", pos); result = Statistics(mask);', (1,)),
    ("sample a 2D field with nonzero output", RECTANGLE +
     ' sampled = Sample(field, 12); result = Inquire(sampled, "is empty");', (0,)),
    ("sample a box within all three coordinate bounds", VOLUME +
     ' sampled = Sample(field, 30); pos = Extract(sampled, "positions");'
     ' mask = Compute("($0.x>=0)&&($0.x<=2)&&($0.y>=0)&&($0.y<=3)&&($0.z>=0)&&($0.z<=4)", pos);'
     ' result = Statistics(mask);', (1,)),
    ("sample interpolates a linear scalar field", VOLUME +
     ' sampled = Sample(field, 20); pos = Extract(sampled, "positions"); data = Extract(sampled);'
     ' residual = Compute("abs($0.x+$0.y+$0.z-$1)", pos, data); result = Statistics(residual);', (0,)),
    ("sample an irregular triangulated surface", POINTS +
     ' mesh = Connect(field); sampled = Sample(mesh, 24); pos = Extract(sampled, "positions");'
     ' data = Extract(sampled); residual = Compute("abs(1+$0.x+2*$0.y-$1)", pos, data);'
     ' result = Statistics(residual);', (0,)),
    ("sample an isosurface and preserve its level", VOLUME +
     ' mesh = Isosurface(field, 4.5); sampled = Sample(mesh, 15); pos = Extract(sampled, "positions");'
     ' residual = Compute("abs($0.x+$0.y+$0.z-4.5)", pos); result = Statistics(residual);', (0,)),
    ("streamline starts at the supplied seed", STREAM +
     ' pos = Extract(traced, "positions"); result = Select(pos, 0);', (0.25, 0.5, 0.5)),
    ("streamline follows a constant velocity to the requested time", STREAM +
     ' pos = Extract(traced, "positions"); x = Compute("$0.x", pos);'
     ' mean, sd, var, lo, result = Statistics(x);', (0.75,)),
    ("streamline has no transverse drift", STREAM +
     ' pos = Extract(traced, "positions"); err = Compute("abs($0.y-0.5)+abs($0.z-0.5)", pos);'
     ' result = Statistics(err);', (0,)),
    ("streamline accepts multiple starting points", FLOW +
     ' lines = Streamline(field, {[0.25 0.25 0.5] [0.25 0.75 0.5]}, head=0.5);'
     ' result = Inquire(lines, "member count");', (2,)),
    ("streamline preserves velocity along the path", STREAM +
     ' data = Extract(traced); mag = Compute("mag($0)", data); result = Statistics(mag);', (1,)),
    ("streamline on tetrahedral connectivity follows the same velocity", FLOW +
     ' tetrahedra = Refine(field, "tetrahedra"); lines = Streamline(tetrahedra, [0.25 0.5 0.5], head=0.5);'
     ' traced = Select(lines, 0);'
     ' pos = Extract(traced, "positions"); x = Compute("$0.x", pos);'
     ' mean, sd, var, lo, result = Statistics(x);', (0.75,)),
    ("plane through a volume retains the requested z coordinate", VOLUME +
     ' plane = MapToPlane(field, [1 1 2], [0 0 1]); pos = Extract(plane, "positions");'
     ' error = Compute("abs($0.z-2)", pos); result = Statistics(error);', (0,)),
    ("oblique plane lies at its requested level", VOLUME +
     ' plane = MapToPlane(field, [1 1 2], [1 1 1]); pos = Extract(plane, "positions");'
     ' error = Compute("abs($0.x+$0.y+$0.z-4)", pos); result = Statistics(error);', (0,)),
    ("plane projection interpolates the original field", VOLUME +
     ' plane = MapToPlane(field, [1 1 2], [0 0 1]); pos = Extract(plane, "positions"); data = Extract(plane);'
     ' error = Compute("abs($0.x+$0.y+$0.z-$1)", pos, data); result = Statistics(error);', (0,)),
    ("post data from positions to connection averages", RECTANGLE +
     ' posted = Post(field, "connections"); result = Extract(posted);', (3.5, 6.5)),
    ("post connection averages back to adjacent positions", RECTANGLE +
     ' cells = Post(field, "connections"); points = Post(cells, "positions"); result = Extract(points);',
     (3.5, 5, 6.5, 3.5, 5, 6.5)),
    ("isolate duplicates the shared edge vertices", RECTANGLE +
     ' isolated = Isolate(field); result = Inquire(isolated, "positions counts");', (8,)),
    ("isolating cells at half scale quarters total area", RECTANGLE +
     ' isolated = Isolate(field, 0.5); result = Measure(isolated, "area");', (3,)),
    ("isolating cells at unit scale preserves area", RECTANGLE +
     ' isolated = Isolate(field, 1.0); result = Measure(isolated, "area");', (12,)),
    ("irregular refinement subdivides each triangle into four", POINTS +
     ' mesh = Connect(field); fine = Refine(mesh, 1); result = Inquire(fine, "connections counts");', (8,)),
    ("irregular refinement preserves area", POINTS +
     ' mesh = Connect(field); fine = Refine(mesh, 2); result = Measure(fine, "area");', (4,)),
    ("automatic regrid fills a 2D regular grid", POINTS +
     ' grid = AutoGrid(field, 2.0, radius="infinity"); result = Inquire(grid, "is 2d grid positions");', (1,)),
    ("automatic regrid preserves a constant scattered field",
     ' field = Construct({[0.0 0] [2.0 0] [0.0 2] [2.0 2]}, data={7.0 7 7 7});'
     ' grid = AutoGrid(field, 2.0, 2, "infinity"); data = Extract(grid); result = Statistics(data);', (7,)),
    ("grid constructs a three-dimensional brick",
     ' grid = Grid([0 0 0], "brick", {[1 0 0] [0 1 0] [0 0 1]}, {2 3 4});'
     ' result = Inquire(grid, "positions counts");', (24,)),
    ("crosshair grid retains its central origin",
     ' grid = Grid([4 5 6], "crosshair", {[1 0 0] [0 2 0] [0 0 3]}, {3 3 3});'
     ' box, result = ShowBox(grid);', (4, 5, 6)),
    ("ellipse grid points lie on the ellipse",
     ' g = Grid([0 0 0], "ellipse", {[2 0 0] [0 1 0]}, 12); p = Extract(g, "positions");'
     ' err = Compute("abs($0.x*$0.x/4+$0.y*$0.y-1)", p); result = Statistics(err);', (0,)),
    ("morphological dilation grows an impulse through a cross", IMPULSE +
     ' dilated = Morph(field, "dilate", "4-connected"); data = Extract(dilated); result = Statistics(data);', (0.2,)),
    ("morphological erosion shrinks a block to the center", BLOCK +
     ' eroded = Morph(field, "erode", "box"); data = Extract(eroded); result = Statistics(data);', (0.04,)),
    ("morphological opening removes an isolated positive point", IMPULSE +
     ' opened = Morph(field, "open", "box"); data = Extract(opened); result = Statistics(data);', (0,)),
    ("morphological closing fills a one-pixel hole",
     IMPULSE + ' hole = Compute("1-$0", field); closed = Morph(hole, "close", "box");'
     ' data = Extract(closed); result = Statistics(data);', (1,)),
    ("density histogram equalization preserves position count", RECTANGLE +
     ' balanced = Equalize(field, 3); result = Inquire(balanced, "positions counts");', (6,)),
    ("histogram equalization preserves ordering of scalar values", RECTANGLE +
     ' balanced = Equalize(field, 3); values = Extract(balanced);'
     ' lo = Select(values, 0); hi = Select(values, 5); result = Compute("$0<$1", lo, hi);', (1,)),
    ("rubber sheet scales displacement by the supplied multiplier", SURFACE +
     ' raised = RubberSheet(field, 2, 0, 10); pos = Extract(raised, "positions");'
     ' z = Compute("$0.z", pos); mean, sd, var, lo, result = Statistics(z);', (20,)),
    ("rubber sheet preserves x and y coordinates", SURFACE +
     ' raised = RubberSheet(field, 2, 0, 10); original = Extract(field, "positions");'
     ' displaced = Extract(raised, "positions"); diff = Compute("abs($0.x-$1.x)+abs($0.y-$1.y)", original, displaced);'
     ' result = Statistics(diff);', (0,)),
    ("band remaps cells to the corresponding lower value", SURFACE +
     ' band = Band(field, {3.0 7.0}, remap="low"); data = Extract(band);'
     ' valid = Compute("($0==0)||($0==3)||($0==7)", data); result = Statistics(valid);', (1,)),
    ("band with original values preserves area", SURFACE +
     ' band = Band(field, {3.0 7.0}, remap="original"); result = Measure(band, "area");', (12,)),
]

VISUALIZATION = [
    ("position normals on a plane have unit z magnitude", SURFACE +
     ' surface = Normals(field, "positions"); normals = Extract(surface, "normals");'
     ' z = Compute("abs($0.z)", normals); result = Statistics(z);', (1,)),
    ("connection normals contain one vector per cell", SURFACE +
     ' surface = Normals(field, "connections"); result = Inquire(surface, "items", "normals");', (2,)),
    ("faceted shading creates normals for each triangle", SURFACE +
     ' mesh = Refine(field, "triangles"); shaded = Shade(mesh, 1, "faceted");'
     ' result = Inquire(shaded, "items", "normals");', (4,)),
    ("smooth shading stores its configured ambient coefficient", SURFACE +
     ' shaded = Shade(field, 1, "smooth", ambient=0.4); result = Attribute(shaded, "ambient");', (0.4,)),
    ("distant light is a light object",
     ' light = Light([0 0 1], "white"); result = Inquire(light, "is light");', (1,)),
    ("ambient light is a light object",
     ' light = AmbientLight([0.25 0.5 0.75]); result = Inquire(light, "is light");', (1,)),
    ("auto camera looks at the bounding box center", SURFACE +
     ' camera = AutoCamera(field, "front"); result = Inquire(camera, "camera to");', (1, 3, 0)),
    ("top camera lies above the center along y", SURFACE +
     ' camera = AutoCamera(field, "top", up=[0 0 1]); to = Inquire(camera, "camera to");'
     ' origin = Inquire(camera, "camera from"); result = Compute("$0.y>$1.y", origin, to);', (1,)),
    ("auto camera keeps the requested horizontal resolution", SURFACE +
     ' camera = AutoCamera(field, "off-diagonal", resolution=128);'
     ' result = Inquire(camera, "camera resolution");', (128,)),
    ("cube glyph has visible triangular geometry", POINTS +
     ' glyph = Glyph(field, "cube", scale=0.25); result = Inquire(glyph, "connection type");', "triangles"),
    ("automatic circle glyph expands each point into geometry", POINTS +
     ' glyph = AutoGlyph(field, "circle"); n = Inquire(glyph, "positions counts"); result = Compute("$0>4", n);', (1,)),
    ("arrow glyphs for a vector field are nonempty", FLOW +
     ' glyph = Glyph(field, "arrow2D", scale=0.25); result = Inquire(glyph, "is empty");', (0,)),
    ("doubling square glyph scale quadruples its area",
     ' f = Construct({[0.0 0 0] [4.0 0 0]}, data={1.0 1.0});'
     ' g1 = Glyph(f, "square", scale=0.5); g2 = Glyph(f, "square", scale=1.0);'
     ' a = Measure(g1, "area"); b = Measure(g2, "area"); result = Compute("$1/$0", a, b);', (4,)),
    ("flat-capped tube generates quads from a line", PATH +
     ' tube = Tube(colored, 0.25, 8, "flat"); result = Inquire(tube, "connection type");', "quads"),
    ("larger tube polygon count yields more vertices", PATH +
     ' t1 = Tube(colored, 0.25, 6); t2 = Tube(colored, 0.25, 12);'
     ' n1 = Inquire(t1, "positions counts"); n2 = Inquire(t2, "positions counts");'
     ' result = Compute("$1>$0", n1, n2);', (1,)),
    ("ribbon generates quads from a line", PATH +
     ' ribbon = Ribbon(colored, 0.25); result = Inquire(ribbon, "connection type");', "quads"),
    ("ribbon surface area follows the specified width", PATH +
     ' narrow = Ribbon(colored, 0.25); wide = Ribbon(colored, 0.5);'
     ' a = Measure(narrow, "area"); b = Measure(wide, "area"); result = Compute("$1/$0", a, b);', (2,)),
    ("text creates renderable geometry",
     ' text = Text("OpenDX", [1 2 3], 0.5, "fixed"); box, center = ShowBox(text);'
     ' result = Compute("$0.z", center);', (3,)),
    ("text height scales the geometry",
     ' a = Text("DX", height=1, font="fixed"); b = Text("DX", height=2, font="fixed");'
     ' box1, p1 = ShowBox(a); box2, p2 = ShowBox(b); result = Compute("$1.x/$0.x", p1, p2);', (2,)),
    ("plot produces a renderable scene", LINE +
     ' plot = Plot(field, {"distance" "value"}, {5 5}, frame=1);'
     ' camera = AutoCamera(plot, resolution=48); image = Render(plot, camera); result = Inquire(image, "is image");', (1,)),
    ("plot permits logarithmic y for positive samples", LINE +
     ' plot = Plot(field, type={"lin" "log"}); result = Inquire(plot, "is empty");', (0,)),
    ("plot supports a second y axis", LINE +
     ' second = Compute("$0*10", field); plot = Plot(field, input2=second, label2="scaled");'
     ' result = Inquire(plot, "is empty");', (0,)),
    ("auto axes draw a scene with explicit labels", COLORED +
     ' camera = AutoCamera(colored, "off-diagonal", resolution=40);'
     ' axes = AutoAxes(colored, camera, {"x" "y" "z"}, ticks=5, frame=1, grid=1);'
     ' image = Render(axes, camera); result = Inquire(image, "is image");', (1,)),
    ("pie chart creates one wedge per value",
     ' wedges, edges, labels, percents, colors = Pie({1.0 1 2}); result = Inquire(wedges, "member count");', (3,)),
    ("pie chart reports the normalized percentages",
     ' wedges, edges, labels, percents, colors = Pie({1.0 1 2}); result = Select(percents, 2);', "50.00 %"),
    ("3D pie places the top wedge at the requested height",
     ' wedges = Pie({1.0 1 2}, height={3.0 3 3}, heightscale=3.0, heightmin=0, heightmax=3);'
     ' wedge = Select(wedges, 0); pos = Extract(wedge, "positions");'
     ' z = Compute("$0.z", pos); result = Statistics(z);', (3,)),
    ("auto color respects zero saturation", SURFACE +
     ' mapped = AutoColor(field, saturation=0.0); colors = Extract(mapped, "colors");'
     ' delta = Compute("abs($0.x-$0.y)+abs($0.y-$0.z)", colors); result = Statistics(delta);', (0,)),
    ("auto color applies the requested out-of-range color", SURFACE +
     ' mapped = AutoColor(field, min=2.0, max=8.0, outofrange="green");'
     ' colors = Extract(mapped, "colors"); first = Select(colors, 0); last = Select(colors, 5);'
     ' result = List(first, last);', (0, 1, 0, 0, 1, 0)),
    ("overlay with zero blend preserves the base image background", IMAGE + SECOND_IMAGE +
     ' combined = Overlay(image, second, 0.0); colors = Extract(combined, "colors"); result = Select(colors, 0);', (0, 1, 0)),
    ("overlay with full blend preserves the overlay image background", IMAGE + SECOND_IMAGE +
     ' combined = Overlay(image, second, 1.0); colors = Extract(combined, "colors"); result = Select(colors, 0);', (0, 0, 1)),
    ("overlay blends two image backgrounds evenly", IMAGE + SECOND_IMAGE +
     ' combined = Overlay(image, second, 0.5); colors = Extract(combined, "colors"); result = Select(colors, 0);', (0, 0.5, 0.5)),
    ("arrange places two images side by side", IMAGE + SECOND_IMAGE +
     ' group = Collect(image, second); arranged = Arrange(group, 2);'
     ' WriteImage(arranged, "grid", "rgb"); merged = ReadImage("grid", "rgb");'
     ' result = Inquire(merged, "positions grid counts");', (20, 80)),
    ("arrange stacks two images vertically", IMAGE + SECOND_IMAGE +
     ' group = Collect(image, second); arranged = Arrange(group, 1);'
     ' WriteImage(arranged, "grid", "rgb"); merged = ReadImage("grid", "rgb");'
     ' result = Inquire(merged, "positions grid counts");', (40, 40)),
    ("image quantization preserves grid dimensions", IMAGE +
     ' q = QuantizeImage(image, 8); result = Inquire(q, "positions grid counts");', (20, 40)),
    ("image quantization provides a color map", IMAGE +
     ' q = QuantizeImage(image, 8); result = Inquire(q, "has component", "color map");', (1,)),
    ("image quantization preserves the dominant hues", IMAGE +
     ' q = QuantizeImage(image, 8); colors = Extract(q, "colors"); map = Extract(q, "color map");'
     ' index0 = Select(colors, 0); index1 = Select(colors, 420);'
     ' blue = Select(map, index0); red = Select(map, index1);'
     ' result = Compute("($0.z>$0.x)&&($1.x>$1.z)", blue, red);', (1,)),
]

INTERACTORS = [
    ("integer interactor starts at the minimum", 'result = Integer("n", min=3, max=9, start="minimum");', (3,)),
    ("integer interactor starts at the midpoint", 'result = Integer("n", min=3, max=9, start="midpoint");', (6,)),
    ("integer interactor starts at the maximum", 'result = Integer("n", min=3, max=9, start="maximum");', (9,)),
    ("integer interactor keeps an in-range current value",
     'result = Integer("n", value=7, min=3, max=9, start="minimum");', (7,)),
    ("integer interactor infers data range", 'result = Integer("n", data={-5 4 7}, start="maximum");', (7,)),
    ("integer list initializes evenly spaced values",
     'result = IntegerList("n", min=0, max=12, nitems=4);', (0, 4, 8, 12)),
    ("scalar interactor honors fractional limits",
     'result = Scalar("n", min=0.25, max=1.75, start="midpoint");', (1,)),
    ("scalar interactor keeps its supplied value",
     'result = Scalar("n", value=1.25, min=0.25, max=1.75, start="minimum");', (1.25,)),
    ("scalar interactor infers limits from field values", LINE +
     'result = Scalar("n", data=field, start="maximum");', (5,)),
    ("scalar list initializes evenly spaced values",
     'result = ScalarList("n", min=0.0, max=1.5, nitems=4);', (0, 0.5, 1, 1.5)),
    ("vector interactor initializes each component at its midpoint",
     'result = Vector("v", min=[1.0 4 8], max=[5.0 8 16], start="midpoint");', (3, 6, 12)),
    ("vector interactor infers component extrema independently",
     'result = Vector("v", data={[1.0 5] [3.0 2] [2.0 9]}, start="maximum");', (3, 9)),
    ("vector list initializes interpolated component values",
     'result = VectorList("v", min=[0.0 2], max=[4.0 8], nitems=3);', (0, 2, 2, 5, 4, 8)),
    ("selector defaults to the first entry",
     'result, label = Selector("s", stringdata={"alpha" "beta"}, valuelist={12 29});', (12,)),
    ("selector resolves a selected name to its parallel value",
     'result, label = Selector("s", currentstring="beta", stringdata={"alpha" "beta"}, valuelist={12 29});', (29,)),
    ("selector derives names and indices from a named group",
     ' group = CollectNamed(7, "low", 11, "high");'
     ' result, label = Selector("s", currentstring="high", stringdata=group);', (1,)),
    ("selector can emit a selected string value",
     'result, label = Selector("s", currentstring="beta", stringdata={"alpha" "beta"},'
     ' valuelist={"x" "y"});', "y"),
    ("selector list returns all requested selections",
     'result, labels = SelectorList("s", currentstring={"alpha" "gamma"},'
     ' stringdata={"alpha" "beta" "gamma"}, valuelist={12 29 43});', (12, 43)),
]

GENERAL_HEADER = """file = sample.dat
grid = 2 x 3
format = {format}
interleaving = {interleaving}
majority = {majority}
field = {fields}
structure = {structure}
type = {types}
dependency = {dependency}
positions = {positions}

end
"""


def general_fixture(data, *, format="text", majority="row", fields="data", structure="scalar",
                    interleaving="record",
                    types="float", dependency="positions", positions="1.0, 2.0, 4.0, 3.0"):
    return {
        "sample.general": GENERAL_HEADER.format(
            format=format, majority=majority, fields=fields, structure=structure, interleaving=interleaving,
            types=types, dependency=dependency, positions=positions),
        "sample.dat": data,
    }


GENERAL = 'field = Import("sample.general", format="general");'
TEXT_GRID = general_fixture("1 2 3\n4 5 6\n")
COLUMNS = general_fixture("1 4\n2 5\n3 6\n", majority="column")
TWO_FIELDS = general_fixture("1 2 3 4 5 6\n10 11 20 21 30 31 40 41 50 51 60 61\n",
                             fields="temperature, velocity", structure="scalar, 2-vector",
                             types="float, float", dependency="positions, positions", interleaving="record-vector")
SPREADSHEET = {"readings.csv": 'station,reading\n"North, hall",14.5\n"South wing",22.25\n'}


INTERCHANGE = [
    ("general array import reads row-major numeric data", GENERAL + ' result = Extract(field);',
     (1, 2, 3, 4, 5, 6), TEXT_GRID),
    ("general array import reorders column-major numeric data", GENERAL + ' result = Extract(field);',
     (1, 2, 3, 4, 5, 6), COLUMNS),
    ("general array import preserves grid spacing", GENERAL + ' result = Inquire(field, "deltas");',
     "{[2 0] [0 3]}", TEXT_GRID),
    ("general array import preserves a nonzero origin", GENERAL + ' result = Inquire(field, "origin");',
     (1, 4), TEXT_GRID),
    ("general array reads big-endian signed short data", GENERAL + ' result = Extract(field);',
     (-256, -1, 0, 1, 256, 30000),
     general_fixture(pack(">6h", -256, -1, 0, 1, 256, 30000), format="msb binary", types="short")),
    ("general array reads little-endian signed short data", GENERAL + ' result = Extract(field);',
     (-256, -1, 0, 1, 256, 30000),
     general_fixture(pack("<6h", -256, -1, 0, 1, 256, 30000), format="lsb binary", types="short")),
    ("general array reads big-endian float data", GENERAL + ' result = Extract(field);',
     (0, -0.25, 3.5, 4, 5, 512.125),
     general_fixture(pack(">6f", 0, -0.25, 3.5, 4, 5, 512.125), format="msb binary")),
    ("general array selects the requested vector variable",
     ' field = Import("sample.general", "velocity", "general"); result = Extract(field);',
     (10, 11, 20, 21, 30, 31, 40, 41, 50, 51, 60, 61), TWO_FIELDS),
    ("general array selects the requested scalar variable",
     ' field = Import("sample.general", "temperature", "general"); result = Extract(field);',
     (1, 2, 3, 4, 5, 6), TWO_FIELDS),
    ("general array imports connection-dependent data",
     GENERAL + ' result = Extract(field);', (13, 17), general_fixture("13 17\n", dependency="connections")),
    ("spreadsheet honors delimiters inside quoted names",
     ' field = ImportSpreadsheet("readings.csv", ",", labelline=1); names = Extract(field, "station");'
     ' result = Select(names, 0);', '"North, hall"', SPREADSHEET),
    ("spreadsheet preserves numeric columns alongside quoted text",
     ' field = ImportSpreadsheet("readings.csv", ",", labelline=1); result = Extract(field, "reading");',
     (14.5, 22.25), SPREADSHEET),
    ("RGB reader accepts a handwritten pixel fixture",
     ' image = ReadImage("hand.rgb", "rgb", width=2, height=1, colortype="byte"); result = Extract(image, "colors");',
     (255, 0, 0, 0, 255, 128), {"hand.rgb": bytes([255, 0, 0, 0, 255, 128])}),
    ("RGB writer produces the expected byte length and corner color", IMAGE +
     ' WriteImage(image, "output", "rgb"); result = Inquire(image, "is image");', (1,), {},
     {"output.rgb": (2400, b"\x00\x00\xff", b"")}),
    ("color PostScript writer emits an EPS bounding box", IMAGE +
     ' WriteImage(image, "frame", "eps color"); result = Inquire(image, "is image");', (1,), {},
     {"frame.epsf": (None, b"%!PS-Adobe", b"%%BoundingBox:")}),
    ("grayscale PostScript writer emits a PostScript document", IMAGE +
     ' WriteImage(image, "frame", "ps gray"); result = Inquire(image, "is image");', (1,), {},
     {"frame.ps": (None, b"%!PS-Adobe", b"image")}),
    ("VRML exporter writes indexed geometry", COLORED +
     ' Export(colored, "surface.wrl", "vrml"); result = Inquire(colored, "is field");', (1,), {},
     {"surface.wrl": (None, b"#VRML", b"IndexedFaceSet")}),
]

PIPELINE_ERRORS = [
    ("reject a streamlines input with scalar data", VOLUME +
     ' result = Streamline(field, [0.25 0.5 0.5]);', r"Streamline.*vector"),
    ("reject a zero plane normal", VOLUME +
     ' result = MapToPlane(field, [0 0 1], [0 0 0]);', r"MapToPlane.*(normal|zero)"),
    ("reject an unsupported glyph type", POINTS + ' result = Glyph(field, "unrecognized");', r"Glyph.*(glyph|unrecognized)"),
    ("reject an unsupported morphology operation", BLOCK +
     ' result = Morph(field, "unknown");', r"Morph.*(operation|unknown)"),
    ("reject a nonpositive sample count", VOLUME + ' result = Sample(field, 0);', r"Sample.*(samples|density|positive|number)"),
    ("reject an unsupported auto-camera direction", SURFACE +
     ' result = AutoCamera(field, "underground");', r"AutoCamera.*(direction|underground)"),
    ("reject an invalid shading mode", SURFACE +
     ' result = Shade(field, 1, "unknown");', r"Shade.*(unknown|how|smooth|faceted)"),
    ("reject blend outside its allowed range", IMAGE + SECOND_IMAGE +
     ' result = Overlay(image, second, 1.5);', r"Overlay.*(blend|between|range)"),
    ("reject a nonsensical array count in a general header",
     'result = Import("sample.general", format="general");',
     r"Import.*(grid|count|positive|number|integer)", {
         **TEXT_GRID, "sample.general": TEXT_GRID["sample.general"].replace("2 x 3", "two x three")}),
]

PIPELINE = SCIENTIFIC + VISUALIZATION + INTERACTORS + INTERCHANGE
