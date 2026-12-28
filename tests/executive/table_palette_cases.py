# SPDX-License-Identifier: MIT
"""Lookup table traversal, matched category summaries, and color maps."""

from json import dumps


TABLE_PALETTE_CASES = []
TABLE_PALETTE_ERRORS = []

KEYS = (
    'table = Construct([0],[1],[5],{11 23 37 53 71});'
    ' table = Replace({" Alpha" "Beta " " Gamma " "delta key" "last!"},table,dstname="key");'
)
for mode, labels, expected in (
    ('"none"', (" Alpha", "Beta", "last!"), (11, -1, 71)),
    ('"lspace"', ("Alpha", "missing", "Gamma "), (11, -1, 37)),
    ('"rspace"', ("missing", "Beta", " Gamma"), (-1, 23, 37)),
    ('"lrspace"', ("Alpha", "Beta", "Gamma"), (11, 23, 37)),
    ('{"lspace" "rspace"}', ("Alpha", "Beta", "Gamma"), (11, 23, 37)),
    ('"space"', ("Alpha", "d e l t a k e y", "last!"), (11, 53, 71)),
    ('"punctuation"', ("last", "la!st", "missing"), (71, 71, -1)),
    ('{"case" "space" "punctuation"}', ("ALPHA", "DELTA-KEY", "LAST"), (11, 53, 71)),
):
    strings = "{" + " ".join(map(dumps, labels)) + "}"
    TABLE_PALETTE_CASES.append((
        f"Lookup normalizes labels with ignore={mode}", KEYS
        + f' result = Lookup({strings},table,lookup="key",ignore={mode},notFound=-1);', expected,
    ))

TABLE_PALETTE_CASES += [
    ("Lookup preserves vector values and uses a vector fallback",
     KEYS + ' table = Replace({[1.0 3] [5 7] [9 11] [13 15] [17 19]},table,dstname="vector");'
     ' result = Lookup({"last!" "missing" " Alpha"},table,lookup="key",value="vector",notFound=[-1 2]);',
     (17, 19, -1, 2, 1, 3)),
    ("Lookup uses an explicit string fallback for an absent key",
     KEYS + ' table = Replace({"a" "b" "c" "d" "e"},table,dstname="text");'
     ' vals = Lookup({"missing" "last!"},table,lookup="key",value="text",notFound="?");'
     ' p = Select(vals,0); q = Select(vals,1); result = Format("%s:%s",p,q);', "?:e"),
    ("Lookup can find matches against float-valued keys",
     KEYS + ' table = Replace({-0.5 0.25 3.25 4.5 9.75},table,dstname="floatkey");'
     ' result = Lookup({3.25 7.0 -0.5},table,lookup="floatkey",notFound=-1);', (37, -1, 11)),
    ("Lookup uses an input field's table component when the table is omitted",
     'f = Construct([0],[1],[4],{1 0 1 3});'
     ' f = Replace({17 29 53 71},f,dstname="data lookup"); mapped = Lookup(f);'
     ' result = Extract(mapped,"lookedup");', (29, 17, 29, 71)),
    ("Lookup writes a specified destination without changing the data",
     'f = Construct([0],[1],[4],{1 0 1 3});'
     ' mapped = Lookup(f,{17 29 53 71},destination="mapped");'
     ' a = Extract(mapped); b = Extract(mapped,"mapped"); result = List(a,b);',
     (1, 0, 1, 3, 29, 17, 29, 71)),
]

for container, setup, extract_first in (
    ("group", 'object = Collect(a,b);', 'member = Select(mapped,0);'),
    ("named group", 'object = CollectNamed(a,"left",b,"right");', 'member = Select(mapped,"left");'),
    ("transform", 'object = Translate(a,[2 3 4]);', 'member = Inquire(mapped,"transform object");'),
):
    TABLE_PALETTE_CASES.append((
        f"Lookup reaches a data component inside a {container}",
        'a = Construct([0],[1],[3],{0 2 1}); b = Construct([0],[1],[3],{1 2 0});'
        + setup + ' mapped = Lookup(object,{17 29 53},destination="mapped");'
        + extract_first + ' result = Extract(member,"mapped");', (17, 53, 29),
    ))

DATA = (
    'f = Construct([0],[1],[6],{3.0 9.0 6.0 10.0 4.0 8.0});'
    ' f = Replace({2 0 2 0 1 2},f,dstname="category");'
    ' f = Replace({31 59 73},f,dstname="labels");'
)
for source, argument, labels in (
    ("maximum category index", "", None),
    ("integer category count", ",lookup=3", None),
    ("explicit lookup component", ',lookup="labels"', (31, 59, 73)),
    ("input lookup values", ",lookup={31 59 73}", (31, 59, 73)),
):
    for name, expected in (("count", (2, 1, 3)), ("mean", (9.5, 4, 17 / 3)), ("accum", (19, 4, 17))):
        TABLE_PALETTE_CASES.append((
            f"CategoryStatistics computes {name} using {source}",
            DATA + f' s = CategoryStatistics(f,"{name}","category","data"{argument});'
            ' result = Extract(s);', expected,
        ))
    if labels:
        component = "labels" if source == "explicit lookup component" else "category lookup"
        TABLE_PALETTE_CASES.append((
            f"CategoryStatistics copies metadata from {source}",
            DATA + f' s = CategoryStatistics(f,"count","category"{argument});'
            f' result = Extract(s,"{component}");', labels,
        ))

PALETTE_FIELD = 'f = Construct([0],[1],[5],{-2.0 0.0 1.0 2.0 4.0});'
for module in ("AutoColor", "AutoGrayScale"):
    for label, argument, colors in (
        ("one named out-of-range color", 'outofrange="blue"', (0, 0, 1, 0, 0, 1)),
        ("different low and high colors", 'outofrange={"blue" "yellow"}', (0, 0, 1, 1, 1, 0)),
        ("one explicit RGB out-of-range color", "outofrange=[0.125 0.5 0.75]", (0.125, 0.5, 0.75) * 2),
        ("different low and high RGB vectors", "outofrange={[0 0.5 1] [1 0.25 0]}", (0, 0.5, 1, 1, 0.25, 0)),
    ):
        TABLE_PALETTE_CASES.append((
            f"{module} honors {label}",
            PALETTE_FIELD + f' colored = {module}(f,min=0.0,max=2.0,{argument});'
            ' rgb = Extract(colored,"colors"); result = Select(rgb,{0 4});', colors,
        ))
    TABLE_PALETTE_CASES.append((
        f"{module} derives range limits from data objects",
        PALETTE_FIELD + ' low = Construct([0],[1],[2],{-4.0 0.0}); high = Construct([0],[1],[2],{2.0 8.0});'
        + f' colored,map = {module}(f,min=low,max=high);'
        ' p = Extract(map,"positions"); mean,sd,var,lo,hi = Statistics(p); result = List(lo,hi);', (-4, 8),
    ))

for component in ("colors", "front colors", "back colors"):
    for value, expected in (('"cyan"', (0, 1, 1)), ("[0.125 0.5 0.75]", (0.125, 0.5, 0.75))):
        TABLE_PALETTE_CASES.append((
            f"Color writes {component} with input {value}",
            PALETTE_FIELD + f' c = Color(f,{value},component="{component}");'
            f' colors = Extract(c,"{component}"); result = Select(colors,2);', expected,
        ))

for color_module, argument, diagnostic in (
    ("AutoColor", "opacity=1.5", "opacity"),
    ("AutoColor", "intensity=-1", "intensity"),
    ("AutoColor", 'start="blue"', "start"),
    ("AutoColor", 'range="wide"', "range"),
    ("AutoColor", "saturation=-1", "saturation"),
    ("AutoColor", "delayed=2", "delayed"),
    ("AutoGrayScale", "start=-0.25", "start"),
    ("AutoGrayScale", "start=0.25,range=-0.5", "start.*range"),
    ("AutoGrayScale", 'hue="red"', "hue"),
    ("AutoGrayScale", "opacity=-0.5", "opacity"),
    ("AutoGrayScale", 'delayed="yes"', "delayed"),
    ("Color", "opacity=1.5", "opacity"),
    ("Color", "color=[1 0]", "color"),
    ("Color", "component=3", "component"),
    ("Color", "delayed=2", "delayed"),
):
    TABLE_PALETTE_ERRORS.append((
        f"{color_module} rejects {argument}",
        PALETTE_FIELD + f" result = {color_module}(f,{argument});", rf"{color_module}.*{diagnostic}",
    ))

TABLE_PALETTE_ERRORS += [
    ("Lookup rejects an unrecognized normalization option",
     KEYS + ' result = Lookup({"last!" "unmatched"},table,lookup="key",ignore="invalid");',
     r"Lookup.*ignore value"),
    ("Lookup rejects incompatible key types",
     KEYS + ' result = Lookup({1 2},table,lookup="key");', r"Lookup.*type.*match"),
    ("Lookup rejects a missing key component",
     KEYS + ' result = Lookup({"last!" "other"},table,lookup="missing");',
     r"Lookup.*lookup component.*missing"),
    ("Lookup rejects a missing value component",
     KEYS + ' result = Lookup({"last!" "other"},table,lookup="key",value="missing");',
     r"Lookup.*value component.*missing"),
    ("Lookup rejects a fallback with the wrong type",
     KEYS + ' result = Lookup({"last!" "other"},table,lookup="key",notFound="none");',
     r"Lookup.*notFound type"),
    ("CategoryStatistics requires a requested lookup component",
     DATA + 'result = CategoryStatistics(f,"count","category",lookup="missing");',
     r"CategoryStatistics.*missing.*lookup"),
    ("CategoryStatistics requires a category component",
     DATA + 'result = CategoryStatistics(f,"count","missing");', r"CategoryStatistics.*missing.*categorical"),
    ("CategoryStatistics rejects vector data when computing a mean",
     DATA + ' f = Replace({[1 2] [3 4] [5 6] [7 8] [9 10] [11 12]},f);'
     ' result = CategoryStatistics(f,"mean","category");', r"CategoryStatistics.*scalar"),
]
