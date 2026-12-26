# SPDX-License-Identifier: MIT
"""Additional deterministic cases for less-exercised executive module paths."""

from advanced_cases import RECTANGLE, VOLUME
from pipeline_cases import SURFACE


def literal(values):
    return "{" + " ".join(str(value) for value in values) + "}"


# Exercise each distinct numeric representation, not just the usual integer
# and float arrays. Use exact binary fractions and representable integers.
TYPES = (
    ("sbyte", "signed byte", (-7, 0, 12)),
    ("ubyte", "unsigned byte", (0, 128, 250)),
    ("short", "short", (-1234, 0, 2345)),
    ("ushort", "unsigned short", (0, 1234, 50000)),
    ("int", "integer", (-123456, 0, 123456)),
    ("uint", "unsigned integer", (0, 123456, 987654)),
    ("float", "float", (-2.5, 0.125, 12.75)),
    ("double", "double", (-2.5, 0.125, 12.75)),
)

NUMERIC_TYPES = [
    (f"{cast} conversion reports its storage type",
     f' typed = Compute("{cast}($0)", {literal(values)}); result = Inquire(typed, "type");',
     typename)
    for cast, typename, values in TYPES
] + [
    (f"{cast} array keeps its values through selection",
     f' typed = Compute("{cast}($0)", {literal(values)}); result = Select(typed, {{2 0 1}});',
     (values[2], values[0], values[1]))
    for cast, _, values in TYPES
]

# New cases exercise branches that operate on alternative object classes and
# parameter representations. Expected coordinates and normals are analytic.
DIRECTIONS = [
    (f"direction {name}", f'result = Direction({az}, {el}, {r});', xyz)
    for name, az, el, r, xyz in (
        ("positive z axis", 0, 0, 3, (0, 0, 3)),
        ("positive x axis", 90, 0, 2, (2, 0, 0)),
        ("negative z axis", 180, 0, 4, (0, 0, -4)),
        ("negative x axis", -90, 0, 5, (-5, 0, 0)),
        ("south pole", 45, -90, 2, (0, -2, 0)),
        ("zero radius", 37, 23, 0, (0, 0, 0)),
        ("oblique vector", 45, 45, 4, (2, 2**0.5 * 2, 2)),
    )
] + [
    ("direction default unit vector", 'result = Direction();', (0, 0, 1)),
    ("direction default elevation and radius", 'result = Direction(90);', (1, 0, 0)),
]

EXPRESSIONS = [
    ("named three-input computation", 'result = Compute2("a*b+c","a",{1 2 3},"b",4,"c",2);', (6, 10, 14)),
    ("named vector inputs", 'result = Compute2("dot(left,right)", "left", [2 3 4], "right", [5 6 7]);', (56,)),
    ("pointwise signed remainder", 'result = Compute("mod($0,3)", {0 1 2 3 4 5 6});', (0, 1, 2, 0, 1, 2, 0)),
    ("pointwise power", 'result = Compute("pow($0, 2)", {0.0 -2 3 4});', (0, 4, 9, 16)),
    ("case-insensitive string comparison", 'result = Compute("stricmp(\'Sample\', \'sample\')");', (0,)),
    ("string length across a list of different lengths", 'result = Compute("strlen($0)", {"a" "abc" "test"});', (1, 3, 4)),
    ("finite values predicate", 'result = Compute("finite($0)", {-2.0 0 4.5});', (1, 1, 1)),
    ("not-a-number predicate on finite values", 'result = Compute("isnan($0)", {-2.0 0 4.5});', (0, 0, 0)),
    ("complex category", 'z = Compute("complex(3,4)"); result = Inquire(z,"category");', "complex"),
    ("quaternion category", 'q = Compute("quaternion(1,2,3,4)"); result = Inquire(q,"category");', "quaternion"),
    ("real category", 'result = Inquire({1 2 3},"category");', "real"),
    ("named computation over a field", RECTANGLE +
     ' f = Compute2("v*2+1","v",field); result = Extract(f);', (1, 7, 13, 9, 15, 21)),
]

STRUCTURES = [
    ("multigrid has the expected type", RECTANGLE +
     ' g = CollectMultiGrid(field,"coarse"); result = Inquire(g,"is multigrid");', (1,)),
    ("multigrid mixes triangles and quads of the same dimension", RECTANGLE +
     ' tri = Refine(field,"triangles"); g = CollectMultiGrid(field,"quads",tri,"triangles");'
     ' result = Inquire(g,"member count");', (2,)),
    ("multigrid member retains data", RECTANGLE +
     ' g = CollectMultiGrid(field,"coarse"); member = Select(g,"coarse"); result = Extract(member);',
     (0, 3, 6, 4, 7, 10)),
    ("multigrid can be converted to a generic group", RECTANGLE +
     ' g = CollectMultiGrid(field,"coarse"); generic = ChangeGroupType(g,"generic");'
     ' result = Inquire(generic,"is generic group");', (1,)),
    ("generic group can be converted to a multigrid", RECTANGLE +
     ' g = CollectNamed(field,"a"); multi = ChangeGroupType(g,"multigrid");'
     ' result = Inquire(multi,"is multigrid");', (1,)),
    ("series can be retagged without changing member data",
     ' s = CollectSeries(7,1.5,9,2.5); tagged = ChangeGroupType(s,"series",{4.0 8.0});'
     ' result = Inquire(tagged,"series positions");', (4, 8)),
    ("series can be converted to a named generic group",
     ' s = CollectSeries(7,1.5,9,2.5); g = ChangeGroupType(s,"generic",{"low" "high"});'
     ' result = Select(g,"high");', (9,)),
    ("copy container retains group attributes but no members",
     ' g = CollectNamed(7,"a",11,"b"); tagged = Options(g,"label","readings");'
     ' header = CopyContainer(tagged); n = Inquire(header,"member count");'
     ' tag = Inquire(header,"has attribute","label"); result = List(n,tag);', (0, 1)),
    ("existing group member inquiry", 'g = CollectNamed(7,"a",11,"b"); result = Inquire(g,"has member","b");', (1,)),
    ("absent group member inquiry", 'g = CollectNamed(7,"a",11,"b"); result = Inquire(g,"has member","c");', (0,)),
    ("attribute absence inquiry", 'result = Inquire(5,"has attribute","units");', (0,)),
    ("switch selects final candidate", 'result = Switch(4,3,5,7,11);', (11,)),
    ("route to a single output", 'a,b,c = Route(2,19); result = Compute("$0",b);', (19,)),
    ("route duplicates object to nonadjacent outputs",
     ' a,b,c,d = Route({1 4},19); missing = Inquire(c,"is null"); result = List(a,d,missing);', (19, 19, 1)),
]

GEOMETRY = [
    ("face normals on quadrilateral cells", SURFACE +
     ' f = FaceNormals(field); n = Extract(f,"normals"); result = Compute("mag($0)",n);', (1, 1)),
    ("face normals after triangulation", SURFACE +
     ' tri = Refine(field,"triangles"); f = FaceNormals(tri); n = Extract(f,"normals");'
     ' result = Compute("mag($0)",n);', (1, 1, 1, 1)),
    ("face normals are perpendicular to the surface", SURFACE +
     ' f = FaceNormals(field); n = Extract(f,"normals"); result = Compute("abs($0.z)",n);', (1, 1)),
    ("rectangular grid has the requested number of positions",
     ' g = Grid([0 0 0],"rectangle",{[2 0 0] [0 3 0]},{3 4});'
     ' result = Inquire(g,"positions counts");', (12,)),
    ("rectangular grid is centered at the supplied point",
     ' g = Grid([5 7 9],"rectangle",{[2 0 0] [0 3 0]},{3 4}); box,result = ShowBox(g);', (5, 7, 9)),
    ("rectangle with a single column becomes a line",
     ' g = Grid([0 0 0],"rectangle",{[2 0 0] [0 3 0]},{1 4});'
     ' result = Inquire(g,"connection type");', "lines"),
    ("rectangle with a single row becomes a line",
     ' g = Grid([0 0 0],"rectangle",{[2 0 0] [0 3 0]},{3 1});'
     ' result = Inquire(g,"positions counts");', (3,)),
    ("linear spline along two-dimensional control points",
     ' p = BSpline({[0.0 0] [2 4] [4 8]},5,2); result = Compute("abs(2*$0.x-$0.y)",p);', (0,) * 5),
    ("linear spline along three-dimensional control points",
     ' p = BSpline({[0.0 0 0] [2 4 6] [4 8 12]},5,2);'
     ' result = Compute("abs(2*$0.x-$0.y)+abs(3*$0.x-$0.z)",p);', (0,) * 5),
    ("slice by numeric first dimension", RECTANGLE +
     ' row = Slice(field,0,0); result = Extract(row);', (0, 3, 6)),
    ("slice by numeric last dimension", VOLUME +
     ' plane = Slice(field,2,0); result = Extract(plane);', (0, 3, 2, 5)),
    ("bounding box after scaling and translation", SURFACE +
     ' scaled = Scale(field,2); moved = Translate(scaled,[3 0 0]); box,result = ShowBox(moved);', (5, 6, 0)),
]

# A screen object has a stable, inspectable class. Rendering selected cases
# additionally verifies that actual annotation geometry reaches the renderer.
ANNOTATIONS = [
    ("single-line caption produces a screen object",
     ' caption = Caption("Temperature"); result = Inquire(caption,"is screen");', (1,)),
    ("multi-line caption produces a screen object",
     ' caption = Caption({"Temperature" "Kelvin"},[0.5 0.8],height=12);'
     ' result = Inquire(caption,"is screen");', (1,)),
    ("caption in pixel coordinates",
     ' caption = Caption("Sample",[5 5],1,font="fixed"); result = Inquire(caption,"is screen");', (1,)),
    ("caption with a vertical baseline",
     ' caption = Caption("Axis",[0.1 0.5],direction=[0 1],up=[-1 0]);'
     ' result = Inquire(caption,"is screen");', (1,)),
    ("caption screen depth is inspectable",
     ' caption = Caption("Axis"); result = Inquire(caption,"screen depth");', (0,)),
    ("legend with named colors",
     ' legend = Legend({"cold" "hot"},{"blue" "red"}); result = Inquire(legend,"is screen");', (1,)),
    ("horizontal legend with numeric RGB colors",
     ' legend = Legend({"cold" "hot"},{[0.0 0 1] [1.0 0 0]},horizontal=1);'
     ' result = Inquire(legend,"is screen");', (1,)),
    ("vertical color bar from a generated colormap", RECTANGLE +
     ' colored,map = AutoColor(field); bar = ColorBar(map,shape=[100 12]);'
     ' result = Inquire(bar,"is screen");', (1,)),
    ("horizontal color bar with a label and tick locations", RECTANGLE +
     ' colored,map = AutoColor(field); bar = ColorBar(map,shape=[100 12],horizontal=1,'
     ' label="Temperature",ticklocations={0.0 5 10},ticklabels={"0" "5" "10"});'
     ' result = Inquire(bar,"is screen");', (1,)),
    ("scale screen updates camera resolution by factor",
     ' caption = Caption("Scale"); cam = Camera(resolution=32);'
     ' scaled,larger = ScaleScreen(caption,2,currentcamera=cam);'
     ' result = Inquire(larger,"camera resolution");', (64,)),
    ("scale screen updates camera to specified final resolution",
     ' caption = Caption("Scale"); cam = Camera(resolution=32);'
     ' scaled,larger = ScaleScreen(caption,finalres=48,currentcamera=cam);'
     ' result = Inquire(larger,"camera resolution");', (48,)),
    ("annotation can be rendered with a scientific field", RECTANGLE +
     ' colored = Color(field,"green"); caption = Caption("Grid");'
     ' scene = Collect(colored,caption); cam = AutoCamera(field,resolution=64,aspect=0.5);'
     ' image = Render(scene,cam); result = Inquire(image,"positions grid counts");', (32, 64)),
    ("legend can be rendered with a scientific field", RECTANGLE +
     ' colored = Color(field,"green"); legend = Legend({"a" "b"},{"red" "blue"},shape=[30 8]);'
     ' scene = Collect(colored,legend); cam = AutoCamera(field,resolution=64,aspect=0.5);'
     ' image = Render(scene,cam); result = Inquire(image,"is image");', (1,)),
]

COLORS = [
    ("RGB to HSV for a non-primary color",
     'result = Convert([0.75 0.5 0.25],"rgb","hsv");', (1/12, 2/3, 0.75)),
    ("HSV with fractional saturation and value",
     'result = Convert([0.5 0.5 0.8],"hsv","rgb");', (0.4, 0.8, 0.8)),
    ("RGB conversion to the same color space preserves values",
     'result = Convert([0.125 0.25 0.5],"rgb","rgb");', (0.125, 0.25, 0.5)),
    ("HSV data in a field is converted to RGB",
     ' f = Construct([0],[1],[3],{[0.0 1 1] [0.5 1 1] [0.0 0 0.5]});'
     ' converted = Convert(f,"hsv","rgb",0); result = Extract(converted);', (1, 0, 0, 0, 1, 1, 0.5, 0.5, 0.5)),
    ("RGB data in a field is converted to HSV",
     ' f = Construct([0],[1],[3],{[1.0 0 0] [0.0 1 1] [0.5 0.5 0.5]});'
     ' converted = Convert(f,"rgb","hsv",0); result = Extract(converted);', (0, 1, 1, 0.5, 1, 1, 0, 0, 0.5)),
    ("named colors are assigned to the back faces", SURFACE +
     ' colored = Color(field,"blue",component="back colors");'
     ' result = Extract(colored,"back colors");', (0, 0, 1) * 6),
]

# Exercise both byte orders with non-symmetric numbers. Compare values and
# declared storage type independently, rather than relying on file existence.
NATIVE_ROUND_TRIPS = [
    (f"{cast} DX {encoding} round trip",
     f' typed = Compute("{cast}($0)", {literal(values)});'
     f' Export(typed,"typed.dx","dx {encoding}"); result = Import("typed.dx",format="dx");',
     values)
    for cast, _, values in TYPES
    for encoding in ("lsb binary follows", "msb binary follows")
] + [
    (f"{cast} DX text round trip preserves storage type",
     f' typed = Compute("{cast}($0)", {literal(values)});'
     ' Export(typed,"typed.dx","dx text follows"); restored = Import("typed.dx",format="dx");'
     ' result = Inquire(restored,"type");', typename)
    for cast, typename, values in TYPES
]

COVERAGE_CASES = (
    NUMERIC_TYPES + DIRECTIONS + EXPRESSIONS + STRUCTURES + GEOMETRY
    + ANNOTATIONS + COLORS + NATIVE_ROUND_TRIPS
)
