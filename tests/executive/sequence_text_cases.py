# SPDX-License-Identifier: MIT
"""Sequence generation and the text conversion branches of Format and Parse."""

from json import dumps


SEQUENCE_TEXT_CASES = []
SEQUENCE_TEXT_ERRORS = []

for syntax, expected in (
    ("start=4, end=16", (4, 16)),
    ("start=4, count=4, delta=3", (4, 7, 10, 13)),
    ("end=14, count=4, delta=3", (5, 8, 11, 14)),
    ("start=16, end=5, delta=-4", (16, 12, 8)),
    ("start=5, end=16, delta=4", (5, 9, 13)),
    ("start=7, end=7, count=4", (7, 7, 7, 7)),
    ("start=7, end=8, delta=0", (7,)),
    ("start=4, end=16, count=4, delta=9", (4, 8, 12, 16)),
    ('start=4, end=8, count=3, method=" LiNeAr "', (4, 6, 8)),
    ("start=0.25, count=4, delta=0.5", (0.25, 0.75, 1.25, 1.75)),
    ("end=1.75, count=4, delta=0.5", (0.25, 0.75, 1.25, 1.75)),
    ("start=1.75, end=0.25, delta=-0.5", (1.75, 1.25, 0.75, 0.25)),
    ("start=0.0, end=1.0, delta=0.1", tuple(i / 10 for i in range(11))),
    ("start=0.125, end=0.625, delta=0.0", (0.125,)),
    ("start=[1.0 8], end=[7.0 2], count=4", (1, 8, 3, 6, 5, 4, 7, 2)),
    ("start=[1.0 8], count=3, delta=[2.0 -3]", (1, 8, 3, 5, 5, 2)),
    ("end=[5.0 2], count=3, delta=[2.0 -3]", (1, 8, 3, 5, 5, 2)),
    ("start=[1.0 1], end=[5.0 5], delta=[2.0 2]", (1, 1, 3, 3, 5, 5)),
    ("start=[[0.0 1] [2 3]], end=[[4.0 5] [6 7]], count=3", tuple(range(4)) + tuple(range(2, 6)) + tuple(range(4, 8))),
):
    SEQUENCE_TEXT_CASES.append((
        f"Enumerate solves for missing inputs with {syntax}",
        f"result = Enumerate({syntax});", expected,
    ))

SEQUENCE_TEXT_CASES += [
    ("Enumerate promotes mixed int and float endpoints",
     'x = Enumerate(1,2.5,4); t = Inquire(x,"type"); result = Format("%s:%g",t,x);',
     "float:{1 1.5 2 2.5}"),
    ("Enumerate preserves double array precision",
     'a = Compute("double($0)",1.25); b = Compute("double($0)",2.75);'
     ' result = Enumerate(a,b,4);', (1.25, 1.75, 2.25, 2.75)),
]

for syntax, diagnostic in (
    ("count=3", "not enough inputs"),
    ("start=1, end=9, count=0", "count"),
    ("start=1, end=9, count=2.5", "count"),
    ('start="low", end=9, count=3', "start"),
    ("start=1, end={5 9}, count=3", "end"),
    ("start=1, end=9, delta={2 3}", "delta"),
    ("start=1, end=4, count=8", "count too large"),
    ("start=1, end=9, delta=-2", "delta must be positive"),
    ("start=9, end=1, delta=2", "delta must be negative"),
    ("start=1.0, end=9.0, delta=-2.0", "delta must be positive"),
    ("start=9.0, end=1.0, delta=2.0", "delta must be negative"),
    ("start=1, end=9, method=2", "method"),
    ('start=1, end=9, method="unknown"', "method"),
):
    SEQUENCE_TEXT_ERRORS.append((
        f"Enumerate rejects {syntax}", f"result = Enumerate({syntax});",
        rf"Enumerate.*{diagnostic}",
    ))

for method in ("log", "log10", "exponential", "geometric", "fibonacci"):
    SEQUENCE_TEXT_ERRORS.append((
        f"Enumerate reports that {method} is unimplemented",
        f'result = Enumerate(1,9,method="{method}");', r"Enumerate.*(not implemented|linear)",
    ))

# Different array shapes select different formatting loops, including lists
# of both two- and three-component vectors.
for label, specifier, value, expected in (
    ("string list", "%s", '{"red" "blue" "gold"}', "red blue gold"),
    ("precision per string", "%.2s", '{"red" "blue" "gold"}', "re bl go"),
    ("first character of a string", "%c", '"sample"', "s"),
    ("first characters of a string list", "%c", '{"red" "blue" "gold"}', "r b g"),
    ("integer character list", "%c", "{65 67 69}", "{A C E}"),
    ("integer list with padding", "%04d", "{7 -2 13}", "{0007 -002 0013}"),
    ("float list", "%.2f", "{1.25 2.5 3.75}", "{1.25 2.50 3.75}"),
    ("exponent list", "%.1e", "{1.0 10.0 100.0}", "{1.0e+00 1.0e+01 1.0e+02}"),
    ("single two-component vector", "%.1f", "[1.5 -2.5]", "[1.5, -2.5]"),
    ("two-component vector list", "%.1f", "{[1.5 2.5] [-3.5 4.5]}", "{[1.5, 2.5] [-3.5, 4.5]}"),
    ("single three-component vector", "%g", "[1.5 2.5 3.5]", "[1.5, 2.5, 3.5]"),
    ("three-component vector list", "%.1f", "{[1.5 2.5 3.5] [4.5 5.5 6.5]}", "{[1.5, 2.5, 3.5] [4.5, 5.5, 6.5]}"),
):
    SEQUENCE_TEXT_CASES.append((
        f"Format handles a {label}", f'result = Format("{specifier}",{value});', expected,
    ))

for label, template, expected in (
    ("literal percent", "left%%right", "left%right"),
    ("hex byte", r"left\x41right", "leftAright"),
    ("one-digit hex escape", r"left\x9right", "left right"),
    ("octal byte", r"left\101right", "leftAright"),
    ("octal escape followed by a nonoctal digit", r"left\519right", "left)9right"),
    ("backslash", r"left\\right", "left\\right"),
    ("escaped question mark", r"left\?right", "left?right"),
    ("unknown percent conversion", "left%qright", "leftqright"),
    ("terminal percent", "left%", "left"),
    ("terminal backslash", "left\\", "left"),
):
    SEQUENCE_TEXT_CASES.append((
        f"Format processes {label}", f"result = Format({dumps(template)});", expected,
    ))

SEQUENCE_TEXT_CASES += [
    ("Format handles a double list",
     'x = Compute("double($0)",{1.25 2.5}); result = Format("%.2f",x);', "{1.25 2.50}"),
    ("Format handles a double vector list",
     'x = Compute("double($0)",{[1.25 2.5] [3.75 5.0]}); result = Format("%.2f",x);',
     "{[1.25, 2.50] [3.75, 5.00]}"),
    ("Format keeps literal separators between mixed argument types",
     'result = Format("%c|%03d|%.2f|%.2s","abc",7,2.5,"gold");', "a|007|2.50|go"),
]

for template, value, diagnostic in (
    ('"%s"', ",42", "string"),
    ('"%c"', ',[1.25 2.5]', "character"),
    ('"%d"', ',"text"', "integer"),
    ('"%d"', ',[7 8]', "integer"),
    ('"%f"', ',"text"', "floating point number"),
    ('"%s"', "", "string"),
    ('"%f"', "", "floating point number"),
    ("4", "", "template"),
):
    SEQUENCE_TEXT_ERRORS.append((
        f"Format rejects argument combination {template}{value}",
        f"result = Format({template}{value});", rf"Format.*{diagnostic}",
    ))

for name, text, specifier, expected in (
    ("signed short hex", "7a", "%hx", (122,)),
    ("long exponent", "-3.125e1", "%le", (-31.25,)),
    ("unsigned short octal", "217", "%ho", (143,)),
    ("width-limited scanset", "abcdef0123", "%3[a-z]", "abc"),
    ("width includes an integer sign", "-427 19", "%3d", (-42,)),
    ("exponent with uppercase input marker", "6.25E-1", "%g", (0.625,)),
    ("octal selection with base autodetection", "0123", "%i", (83,)),
    ("literal bracket in a scanset", "]ab12", "%[]a-b]", "]ab"),
):
    SEQUENCE_TEXT_CASES.append((
        f"Parse reads {name}", f'result = Parse("{text}","{specifier}");', expected,
    ))


# Ordinary measurement records exercise the conversion and literal-matching
# paths independently, including the second and third output objects.
for label, text, specifier, expected in (
    ("signed decimal", "-42", "%d", (-42,)),
    ("decimal with leading plus", "+37", "%d", (37,)),
    ("base-detected hexadecimal", "0x2a", "%i", (42,)),
    ("unsigned decimal", "125", "%u", (125,)),
    ("octal digits", "52", "%o", (42,)),
    ("uppercase hexadecimal digits", "2A", "%x", (42,)),
    ("signed short", "-125", "%hd", (-125,)),
    ("unsigned short decimal", "123", "%hu", (123,)),
    ("signed short with base detection", "023", "%hi", (19,)),
    ("fixed-point single precision", "-2.5", "%f", (-2.5,)),
    ("scientific single precision", "1.25e2", "%e", (125,)),
    ("fixed-point double", "0.125", "%lf", (0.125,)),
    ("scientific double", "-6.25e-1", "%le", (-0.625,)),
    ("general double", "3.125", "%lg", (3.125,)),
    ("word with leading whitespace", "  sample", "%s", "sample"),
    ("word limited by field width", "sample", "%3s", "sam"),
    ("token before a comma", "north,west", "%[^,]", "north"),
    ("numeric character range", "123abc", "%[0-9]", "123"),
    ("literal prefix before conversion", "count=17", "count=%d", (17,)),
    ("literal percent before conversion", "%42", "%%%d", (42,)),
    ("literal suffix after conversion", "25kg", "%dkg", (25,)),
):
    SEQUENCE_TEXT_CASES.append((
        f"scanf coverage: Parse {label}",
        f"result = Parse({dumps(text)},{dumps(specifier)});", expected,
    ))

for label, text, specifier, expected in (
    ("two decimal fields", "12:34", "%d:%d", (12, 34)),
    ("three decimal fields", "1,2,3", "%d,%d,%d", (1, 2, 3)),
    ("three fields with whitespace", "4 8 16", "%d %d %d", (4, 8, 16)),
    ("three double fields", "0.25,0.5,0.75", "%lf,%lf,%lf", (0.25, 0.5, 0.75)),
    ("literal separators and multiple signs", "x=-3;y=5", "x=%d;y=%d", (-3, 5)),
    ("literal percent between values", "12%25", "%d%%%d", (12, 25)),
):
    # Use the actual number of conversions, not unused output positions.
    count = len(expected)
    names = ("a", "b", "c")[:count]
    SEQUENCE_TEXT_CASES.append((
        f"scanf coverage: Parse {label}",
        f"{','.join(names)} = Parse({dumps(text)},{dumps(specifier)});"
        f" result = List({','.join(names)});",
        expected,
    ))

SEQUENCE_TEXT_CASES += [
    ("scanf coverage: Parse default format",
     'result = Parse("station west");', "station"),
    ("scanf coverage: Parse text and number from a labeled record",
     'site, count = Parse("north:17","%[^:]:%d");'
     ' result = Format("%s=%d",site,count);', "north=17"),
    ("scanf coverage: Format and Parse round-trip integer record",
     'record = Format("x=%d;y=%d",-17,29);'
     ' a,b = Parse(record,"x=%d;y=%d"); result = List(a,b);', (-17, 29)),
    ("scanf coverage: Format and Parse round-trip decimal record",
     'record = Format("%.2f,%.2f",1.25,2.5);'
     ' a,b = Parse(record,"%f,%f"); result = List(a,b);', (1.25, 2.5)),
    ("scanf coverage: Format and Parse round-trip word and number",
     'record = Format("%s:%04d","west",23);'
     ' a,b = Parse(record,"%[^:]:%d"); result = Format("%s=%d",a,b);', "west=23"),
]

for label, text, specifier, diagnostic in (
    ("missing second value", "12:", "%d:%d", r"Parse.*format 2 did not match input"),
    ("missing labeled count", "count=", "count=%d", r"Parse.*format 1 did not match input"),
    ("different ordinary label", "site=12", "count=%d", r"Parse.*must match exactly"),
):
    SEQUENCE_TEXT_ERRORS.append((
        f"scanf coverage: Parse reports {label}",
        f"result = Parse({dumps(text)},{dumps(specifier)});", diagnostic,
    ))
