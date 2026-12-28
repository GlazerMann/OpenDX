# SPDX-License-Identifier: MIT
"""Exercise format dispatch, field layouts, and executive object variants."""

from advanced_cases import RECTANGLE, VOLUME


PARSE_FIELDS = tuple(str(i) for i in range(1, 23))
PARSE_OUTPUTS = ",".join(f"out{i}" for i in range(1, 22))

PARSE_CASES = [
    (f"Parse {name}", f'result = Parse("{text}", "{fmt}");', expected)
    for name, text, fmt, expected in (
        ("integer following leading whitespace", "   17", "%d", (17,)),
        ("leading literals", "id=42", "id=%d", (42,)),
        ("trailing literals", "42ms", "%dms", (42,)),
        ("literal percent before conversion", "%12", "%%%d", (12,)),
        ("literal percent after conversion", "75%", "%d%%", (75,)),
        ("hex prefix with auto base", "0x2a", "%i", (42,)),
        ("octal prefix with auto base", "052", "%i", (42,)),
        ("unsigned decimal", "31", "%u", (31,)),
        ("uppercase hex input", "2A", "%x", (42,)),
        ("short integer", "-123", "%hd", (-123,)),
        ("exponent notation", "1.25e2", "%e", (125,)),
        ("double precision scalar", "-3.125", "%lf", (-3.125,)),
        ("width-limited string", "alphabet", "%5s", "alpha"),
        ("positive scanset", "abc123", "%[a-z]", "abc"),
        ("negated scanset", "part:42", "%[^:]", "part"),
        ("scanset with leading bracket", "]abc42", "%[]a-z]", "]abc"),
    )
] + [
    ("Parse fills all 21 output slots",
     f'{PARSE_OUTPUTS} = Parse("{" ".join(PARSE_FIELDS[:21])}", "{" ".join(["%d"] * 21)}");'
     ' result = List(out1,out21);', (1, 21)),
    ("Parse uses its default format", 'result = Parse("word 18");', "word"),
    ("Parse returns both sides of a literal percent",
     ' left,right = Parse("8%16", "%d%%%d"); result = List(left,right);', (8, 16)),
    ("Parse preserves the short result type",
     ' parsed = Parse("12", "%hd"); result = Inquire(parsed,"type");', "short"),
    ("Parse preserves the double result type",
     ' parsed = Parse("1.25", "%lf"); result = Inquire(parsed,"type");', "double"),
    ("Parse handles whitespace between fields",
     ' first,second = Parse("7   -12", "%d %d"); result = List(first,second);', (7, -12)),
]

PARSE_ERRORS = [
    (f"Parse rejects {name}", f'result = Parse("{text}", "{fmt}");', diagnostic)
    for name, text, fmt, diagnostic in (
        ("a mismatched prefix", "code=42", "id=%d", r"Parse.*must match exactly"),
        ("a mismatched suffix", "37cm", "%dmm", r"Parse.*must match exactly"),
        ("a missing separator", "12-34", "%d:%d", r"Parse.*must match exactly"),
        ("a missing trailing literal", "37", "%dmm", r"Parse.*must match exactly"),
        ("a nonnumeric second field", "7:blue", "%d:%d", r"Parse.*format 2 did not match"),
        ("an empty second field", "7:", "%d:%d", r"Parse.*format 2 did not match"),
        ("a scanset mismatch", "42", "%[a-z]", r"Parse.*format 1 did not match"),
        ("a dangling percent", "12", "%d%", r"Parse.*missing format character"),
    )
] + [
    ("Parse rejects a format with more than 21 outputs",
     f'result = Parse("{" ".join(PARSE_FIELDS)}", "{" ".join(["%d"] * 22)}");',
     r"Parse.*more than 21 outputs"),
    ("Parse rejects a nonstring input", 'result = Parse(12);', r"Parse.*string"),
    ("Parse rejects a nonstring format", 'result = Parse("12", 7);', r"Parse.*string"),
]

FORMAT_CASES = [
    (f"Format {name}", f'result = Format("{fmt}", {args});', expected)
    for name, fmt, args, expected in (
        ("escaped percent and integer", "%%:%d", "15", "%:15"),
        ("left aligned text", "|%-6s|", '"sky"', "|sky |"),
        ("scientific notation", "%.2e", "125.0", "1.25e+02"),
        ("fixed precision", "%.3f", "2.125", "2.125"),
        ("precision-limited text", "%.3s", '"planet"', "pla"),
    )
]

FORMAT_LIMIT_TEXT = "a" * 2000
FORMAT_CASES += [
    ("Format accepts exactly 2000 output characters",
     f'result = Format("%s", "{FORMAT_LIMIT_TEXT}");', FORMAT_LIMIT_TEXT),
]
FORMAT_ERRORS = [
    ("Format rejects output over 2000 characters",
     f'result = Format("%s.", "{FORMAT_LIMIT_TEXT}");',
     r"Format.*maximum format buffer length"),
    ("Format rejects a field width over the output limit",
     'result = Format("%2001d", 1);',
     r"Format.*maximum format buffer length"),
    ("Format rejects vector output over the limit",
     'result = Format("%1000.1f", [1.0 2.0]);',
     r"Format.*maximum format buffer length"),
    ("Format rejects a specifier longer than its buffer",
     f'result = Format("%.{"0" * 255}s", "a");',
     r"Format.*specifier is too long"),
]

# A line through the origin stays linear for every supported spline order.
# Point-count and collinearity checks exercise distinct basis-function recursions.
SPLINE_CASES = [
    (f"BSpline order {order} on {dimension}D control points",
     f' p = BSpline({points}, {count}, {order});'
     ' n = Inquire(p,"items");'
     ' start = Select(p,0); a = Compute("$0.x",start);'
     ' residual = Compute("abs(2*$0.x-$0.y)",p); deviation = Statistics(residual);'
     ' result = List(n,a,deviation);',
     (count, 0, 0))
    for order in (2, 3, 4, 5)
    for dimension, points, count in (
        (2, "{[0.0 0] [2 4] [4 8] [6 12] [8 16]}", 7),
        (3, "{[0.0 0 0] [2 4 6] [4 8 12] [6 12 18] [8 16 24]}", 9),
    )
]

# Rotate a two-point horizontal line around the origin, then inspect the
# geometric bounds. Cover both integer and string axis selectors.
ROTATION_CASES = [
    (f"Rotate around {label} as {axis}",
     ' line = Construct([0 0 0], [1 0 0], [2]);'
     f' rotated = Rotate(line,{axis},90);'
     ' box,center = ShowBox(rotated); result = center;',
     center)
    for label, index, center in (
        ("x", 0, (0.5, 0, 0)),
        ("y", 1, (0, 0, -0.5)),
        ("z", 2, (0, 0.5, 0)),
    )
    for axis in (f'"{label}"', index)
]

GEOMETRY_CASES = [
    ("Transform applies a diagonal matrix",
     ' line = Construct([0 0 0],[2 0 0],[2]);'
     ' scaled = Transform(line,[[2 0 0] [0 3 0] [0 0 4]]);'
     ' box,center = ShowBox(scaled); result = center;', (2, 0, 0)),
    ("Transform applies a affine matrix with a translation row",
     ' line = Construct([0 0 0],[2 0 0],[2]);'
     ' shifted = Transform(line,[[1 0 0] [0 1 0] [0 0 1] [4 6 8]]);'
     ' box,center = ShowBox(shifted); result = center;', (5, 6, 8)),
    ("ClipPlane can derive its point from the object", VOLUME +
     ' clipped = ClipPlane(field,normal=[1 0 0]);'
     ' saved = Inquire(clipped,"clipped object"); result = Inquire(saved,"positions counts");',
     (8,)),
    ("ClipBox accepts an object for bounds", VOLUME +
     ' other = Construct([0 0 0],[1 1 1],[2 2 2]);'
     ' clipped = ClipBox(field,other); saved = Inquire(clipped,"clipped object");'
     ' result = Inquire(saved,"positions counts");', (8,)),
    ("ClipBox passes through an object when corners are omitted", RECTANGLE +
     ' same = ClipBox(field); result = Extract(same);', (0, 3, 6, 4, 7, 10)),
    ("ShowPositions samples at a stride", VOLUME +
     ' points = ShowPositions(field,3); result = Inquire(points,"positions counts");', (2,)),
    ("ShowConnections emits edges for a tetrahedral field", VOLUME +
     ' tetra = Refine(field,"tetrahedra"); edges = ShowConnections(tetra);'
     ' result = Inquire(edges,"connection type");', "lines"),
    ("ShowConnections emits edges for a surface", RECTANGLE +
     ' edges = ShowConnections(field); result = Inquire(edges,"connection type");', "lines"),
    ("Rename and Unmark keep data and the renamed component", RECTANGLE +
     ' renamed = Rename(field,"data","temperature"); m = Mark(renamed,"temperature");'
     ' restored = Unmark(m); result = Extract(restored,"temperature");', (0, 3, 6, 4, 7, 10)),
]

GEOMETRY_ERRORS = [
    ("BSpline rejects a fractional output count",
     'result = BSpline({0.0 1 2 3},2.5,3);', r"BSpline.*numitems"),
    ("BSpline rejects zero order",
     'result = BSpline({0.0 1 2 3},6,0);', r"BSpline.*order"),
    ("Rotate rejects an unrecognized string axis", RECTANGLE +
     ' result = Rotate(field,"w",90);', r"Rotate.*axis"),
    ("Rotate rejects an out-of-range numeric axis", RECTANGLE +
     ' result = Rotate(field,3,90);', r"Rotate.*axis"),
    ("Transform rejects a 2x2 tensor", RECTANGLE +
     ' result = Transform(field,[[1 0] [0 1]]);', r"Transform.*transform"),
    ("ClipBox rejects a single corner", RECTANGLE +
     ' result = ClipBox(field,{[0 0 0]});', r"ClipBox.*corners"),
    ("ClipPlane rejects a scalar normal", RECTANGLE +
     ' result = ClipPlane(field,[0 0 0],1);', r"ClipPlane.*normal"),
]

# Distinguish topological dimension, position vector width, and data shape.
GRID_CASES = [
    (f"Inquire {query} on a {dimensions}D field",
     field + f' result = Inquire(field,"{query}");', expected)
    for dimensions, field, counts, data_count in (
        (1, 'field = Construct([0],[0.5],[5],{1 2 3 4 5});', (5,), 5),
        (2, RECTANGLE, (2, 3), 6),
        (3, VOLUME, (2, 2, 2), 8),
    )
    for query, expected in (
        (f"is {dimensions}D grid connections", (1,)),
        (f"is {dimensions % 3 + 1}D grid connections", (0,)),
        (f"is {dimensions}D positions", (1,)),
        (f"is {dimensions % 3 + 1}D positions", (0,)),
        (f"is {dimensions}D connections", (1,)),
        (f"is {dimensions % 3 + 1}D connections", (0,)),
        ("data counts", (data_count,)),
        ("connections grid counts", counts),
    )
]

TYPE_CASES = [
    (f"Inquire {query} on {name}",
     prelude + f' result = Inquire(value,"{query}");', (expected,))
    for name, prelude, query, expected in (
        ("byte data", 'value = Compute("ubyte($0)",{13 7});', "is byte", 1),
        ("signed byte data", 'value = Compute("sbyte($0)",{13 7});', "is byte", 0),
        ("short data", 'value = Compute("short($0)",{13 7});', "is short", 1),
        ("integer data", 'value = List(3,8);', "is integer", 1),
        ("float data", 'value = Compute("float($0)",{3 8});', "is float", 1),
        ("double data", 'value = Compute("double($0)",{3 8});', "is double", 1),
        ("a string list", 'value = List("dry","wet");', "is data string", 1),
        ("a floating-point field", RECTANGLE + ' value = field;', "is float", 1),
        ("a scalar field", RECTANGLE + ' value = field;', "is scalar", 1),
        ("a 2-vector", 'value = [3 8];', "is 2 vector", 1),
        ("a 3-vector", 'value = [3 8 13];', "is 3 vector", 1),
        ("a scalar", 'value = 8;', "is vector", 0),
        ("a matrix", 'value = [[1 2] [3 4]];', "is matrix", 1),
        ("a regular array", RECTANGLE +
         ' pos = Extract(field,"positions"); terms = Inquire(pos,"product terms"); value = Select(terms,0);',
         "is regular array", 1),
        ("a path array", RECTANGLE +
         ' conn = Extract(field,"connections"); terms = Inquire(conn,"mesh terms"); value = Select(terms,0);',
         "is path array", 1),
        ("a product array", RECTANGLE + ' value = Extract(field,"positions");', "is product array", 1),
        ("a mesh array", RECTANGLE + ' value = Extract(field,"connections");', "is mesh array", 1),
    )
]

INQUIRY_CASES = [
    ("Inquire grid counts from a positions array", RECTANGLE +
     ' positions = Extract(field,"positions"); result = Inquire(positions,"grid counts");', (2, 3)),
    ("Inquire grid counts from a field component", RECTANGLE +
     ' result = Inquire(field,"grid counts","connections");', (2, 3)),
    ("Inquire horizontal term of a product array", RECTANGLE +
     ' positions = Extract(field,"positions"); terms = Inquire(positions,"product terms");'
     ' x = Select(terms,0); result = Select(x,1);', (2, 0)),
    ("Inquire inner term of a mesh array", RECTANGLE +
     ' connections = Extract(field,"connections"); terms = Inquire(connections,"mesh terms");'
     ' inner = Select(terms,1); result = Select(inner,1);', (1, 2)),
    ("Inquire counts separate primitive types in a group", RECTANGLE +
     ' line = Construct([0],[1],[3]); combined = Collect(field,line);'
     ' counts = Inquire(combined,"primitives"); result = Select(counts,0);', "2 quads"),
    ("Inquire compares identical strings",
     'result = Inquire("north","string match","north");', (1,)),
    ("Inquire compares case-sensitive strings",
     'result = Inquire("north","string match","North");', (0,)),
    ("Inquire compares object identity",
     ' item = List(2,4); distinct = List(2,5);'
     ' a = Inquire(item,"is same",item); b = Inquire(item,"is same",distinct);'
     ' result = List(a,b);', (1, 0)),
    ("Inquire returns a top-level attribute",
     ' value = Options(2,"units","K"); result = Inquire(value,"attribute","units");', "K"),
    ("Inquire collects numeric attributes from members",
     ' a = Options(5,"weight",3); b = Options(7,"weight",9);'
     ' g = Collect(a,4,b); result = Inquire(g,"member attributes","weight");', (3, 9)),
    ("Inquire collects string attributes from members",
     ' a = Options(5,"units","K"); b = Options(7,"units","Pa");'
     ' g = Collect(a,b); units = Inquire(g,"member attributes","units"); result = Select(units,1);',
     "Pa"),
    ("Inquire returns the source object of an affine transform", RECTANGLE +
     ' moved = Translate(field,[1 2 0]); saved = Inquire(moved,"transform object");'
     ' result = Extract(saved);', (0, 3, 6, 4, 7, 10)),
    ("Inquire returns the translation row of a transform matrix", RECTANGLE +
     ' moved = Translate(field,[1 2 3]); result = Inquire(moved,"transform matrix");',
     (1, 0, 0, 0, 1, 0, 0, 0, 1, 1, 2, 3)),
    ("Inquire returns the requested processor count",
     'result = Inquire(0,"processors");', (1,)),
    ("Inquire keeps an object tag across repeated queries",
     ' f = List(5,8); a = Inquire(f,"object tag"); b = Inquire(f,"object tag");'
     ' result = Compute("$0==$1",a,b);', (1,)),
]

INQUIRY_ERRORS = [
    ("Inquire rejects grid counts on an explicit list",
     'result = Inquire({1 2 3},"grid counts");', r"Inquire.*(grid|list)"),
    ("Inquire rejects a missing component for grid counts", RECTANGLE +
     ' result = Inquire(field,"grid counts","absent");', r"Inquire.*absent"),
    ("Inquire reports a missing attribute",
     'result = Inquire(9,"attribute","units");', r"Inquire.*units"),
    ("Inquire reports a missing member attribute",
     ' g = Collect(2,3); result = Inquire(g,"member attributes","units");', r"Inquire.*units"),
    ("Inquire identifies the unsupported leaf attribute query",
     'result = Inquire(5,"leaf attributes","units");', r"Inquire.*all attributes"),
    ("Inquire rejects transform inspection on an ordinary field", RECTANGLE +
     ' result = Inquire(field,"transform matrix");', r"Inquire.*transformed object"),
]

REPRESENTATION_CASES = (
    PARSE_CASES + FORMAT_CASES + SPLINE_CASES + ROTATION_CASES + GEOMETRY_CASES
    + GRID_CASES + TYPE_CASES + INQUIRY_CASES
)
REPRESENTATION_ERRORS = PARSE_ERRORS + FORMAT_ERRORS + GEOMETRY_ERRORS + INQUIRY_ERRORS
