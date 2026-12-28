# SPDX-License-Identifier: MIT
"""Container mutation, metadata, and component dependency tests."""


FIELD = 'f = Construct([0], [2], [4], {7 11 19 29}); '
WITH_EXTRA = FIELD + (
    ' f = Replace({3 6 9 12}, f, dstname="sample");'
    ' f = Replace({4 8 16 32}, f, dstname="aux");'
)
NAMED = 'g = CollectNamed(17,"first",29,"last"); '
SERIES = 'g = CollectSeries(11,0.25,23,2.5); '
OBJECT_CASES = [
    ("Append can build a generic group without an input group",
     'g = Append(object=11, id="new"); result = Select(g,"new");', (11,)),
    ("Append adds repeated pairs in order",
     NAMED + 'h = Append(g,41,"next",53,"final"); a = Select(h,2); b = Select(h,3); result = List(a,b);',
     (41, 53)),
    ("Append leaves the original group distinct from its result",
     NAMED + 'h = Append(g,41,"next"); a = Inquire(g,"member count");'
     ' b = Inquire(h,"member count"); result = List(a,b);', (2, 3)),
    ("Append accepts an unnamed member in a generic group",
     NAMED + 'h = Append(g,37); result = Select(h,2);', (37,)),
    ("Append skips an empty input pair",
     NAMED + 'h = Append(g,NULL,NULL,37,"next"); result = Select(h,"next");', (37,)),
    ("Append preserves existing series positions and accepts fractional positions",
     SERIES + 'h = Append(g,37,7.75,53,8.5); result = Inquire(h,"series positions");',
     (0.25, 2.5, 7.75, 8.5)),
    ("Append makes an independent series member from the same array",
     'a = {7 13}; g = CollectSeries(a,0.25); h = Append(g,a,2.5);'
     ' result = Inquire(h,"series positions");', (0.25, 2.5)),
    ("ChangeGroupType makes a series from generic members with explicit positions",
     NAMED + 'h = ChangeGroupType(g,"series",{1.25 3.5}); result = Inquire(h,"series positions");',
     (1.25, 3.5)),
    ("ChangeGroupType supplies default series positions",
     NAMED + 'h = ChangeGroupType(g,"series"); result = Inquire(h,"series positions");', (0, 1)),
    ("ChangeGroupType applies explicit names when converting a series",
     SERIES + 'h = ChangeGroupType(g,"generic",{"left" "right"}); result = Select(h,"right");', (23,)),
    ("CopyContainer discards generic members but keeps group attributes",
     NAMED + 'g = Options(g,"label","track"); h = CopyContainer(g);'
     ' label = Attribute(h,"label"); n = Inquire(h,"member count"); result = Format("%s:%d",label,n);',
     "track:0"),
    ("CopyContainer preserves the series class without its members",
     SERIES + 'h = CopyContainer(g); a = Inquire(h,"is series"); b = Inquire(h,"member count");'
     ' result = List(a,b);', (1, 0)),
    ("CopyContainer preserves field attributes and removes components",
     FIELD + 'f = Options(f,"label","track"); h = CopyContainer(f);'
     ' label = Attribute(h,"label"); n = Inquire(h,"component count");'
     ' result = Format("%s:%d",label,n);', "track:0"),
    ("Remove accepts a component list",
     WITH_EXTRA + 'h = Remove(f,{"sample" "aux"}); a = Inquire(h,"has component","sample");'
     ' b = Inquire(h,"has component","aux"); result = List(a,b);',
     (0, 0)),
    ("Remove leaves the input field unchanged",
     WITH_EXTRA + 'h = Remove(f,"sample"); a = Inquire(h,"has component","sample");'
     ' b = Inquire(f,"has component","sample"); result = List(a,b);', (0, 1)),
    ("Rename moves rather than copies the component",
     WITH_EXTRA + 'h = Rename(f,"sample","temperature"); a = Inquire(h,"has component","sample");'
     ' b = Inquire(h,"has component","temperature"); result = List(a,b);', (0, 1)),
    ("Rename uses data as the default destination",
     WITH_EXTRA + 'h = Rename(f,"sample"); result = Extract(h);', (3, 6, 9, 12)),
    ("Replace accepts a source component different from its destination",
     WITH_EXTRA + 'dest = Replace(f,f,"sample","aux");'
     ' result = Extract(dest,"aux");', (3, 6, 9, 12)),
    ("Mark and Unmark restore old data after changing the marked values",
     WITH_EXTRA + 'h = Mark(f,"sample"); h = Compute("$0*2",h); h = Unmark(h);'
     ' a = Extract(h); b = Extract(h,"sample"); result = List(a,b);',
     (7, 11, 19, 29, 6, 12, 18, 24)),
    ("Unmark can save computed data to a different component name",
     WITH_EXTRA + 'h = Mark(f,"sample"); h = Compute("$0+1",h); h = Unmark(h,"derived");'
     ' result = Extract(h,"derived");', (4, 7, 10, 13)),
]


# Apply these operations recursively to generic, named, and series groups. Two
# fields are distinct, so a traversal that handles only the first leaves an
# observable difference in the second.
PAIR = (
    'a = Construct([0], [2], [3], {7 11 19});'
    ' b = Construct([4], [3], [3], {29 37 41});'
    ' a = Replace({2 4 6},a,dstname="sample");'
    ' b = Replace({3 5 7},b,dstname="sample");'
)
for group, create in (
    ("generic group", 'g = Collect(a,b);'),
    ("named group", 'g = CollectNamed(a,"left",b,"right");'),
    ("series", 'g = CollectSeries(a,0.5,b,4.0);'),
):
    for operation, body, expected in (
        ("Remove", 'h = Remove(g,"sample");'
         ' p = Select(h,0); q = Select(h,1); x = Inquire(p,"has component","sample");'
         ' y = Inquire(q,"has component","sample"); result = List(x,y);', (0, 0)),
        ("Rename", 'h = Rename(g,"sample","signal");'
         ' p = Select(h,0); q = Select(h,1); x = Extract(p,"signal");'
         ' y = Extract(q,"signal"); result = List(x,y);', (2, 4, 6, 3, 5, 7)),
        ("Mark", 'h = Mark(g,"sample");'
         ' p = Select(h,0); q = Select(h,1); x = Extract(p);'
         ' y = Extract(q); result = List(x,y);', (2, 4, 6, 3, 5, 7)),
        ("Unmark", 'marked = Mark(g,"sample"); h = Unmark(marked);'
         ' p = Select(h,0); q = Select(h,1); x = Extract(p);'
         ' y = Extract(q); result = List(x,y);', (7, 11, 19, 29, 37, 41)),
        ("Replace", 'h = Replace(g,g,"data","sample");'
         ' p = Select(h,0); q = Select(h,1); x = Extract(p,"sample");'
         ' y = Extract(q,"sample"); result = List(x,y);', (7, 11, 19, 29, 37, 41)),
    ):
        OBJECT_CASES.append((f"{operation} visits both members of a {group}", PAIR + create + body, expected))

for kind, setup, obj in (
    ("scalar array", 'obj = {7 11 19};', "obj"),
    ("string object", 'obj = "sample";', "obj"),
    ("field", FIELD, "f"),
    ("group", NAMED, "g"),
    ("series", SERIES, "g"),
    ("transform", FIELD + 'obj = Translate(f,[1 2 3]);', "obj"),
    ("camera", 'obj = Camera([0 0 0],[0 0 4],2,32);', "obj"),
    ("light", 'obj = AmbientLight([0.1 0.2 0.3]);', "obj"),
):
    prefix = setup + f' a = Options({obj},"color","red","scale",2); '
    OBJECT_CASES += [
        (f"Options can add two attributes to a {kind}",
         prefix + ' x = Attribute(a,"color"); y = Attribute(a,"scale"); result = Format("%s:%d",x,y);',
         "red:2"),
    ]
    if kind in {"string object", "light"}:
        continue
    OBJECT_CASES += [
        (f"Options leaves the original attributes of a {kind} alone",
         prefix + f' x = Inquire({obj},"has attribute","color");'
         ' y = Inquire(a,"has attribute","color"); result = List(x,y);', (0, 1)),
        (f"Options removes an attribute from a {kind} with a null value",
         prefix + ' b = Options(a,"color",NULL); x = Inquire(a,"has attribute","color");'
         ' y = Inquire(b,"has attribute","color"); result = List(x,y);', (1, 0)),
    ]

OBJECT_ERRORS = [
    ("Append rejects a name already present in a group",
     NAMED + 'result = Append(g,41,"last");', r"Append.*last"),
    ("Append rejects a supplied name without its object",
     NAMED + 'result = Append(g,NULL,"missing");', r"Append.*(object|corresponding)"),
    ("Append rejects nonstring generic tags",
     NAMED + 'result = Append(g,41,1.25);', r"Append.*(name|string)"),
    ("Append rejects a series member without a position",
     SERIES + 'result = Append(g,41);', r"Append.*(position|scalar)"),
    ("Append rejects a string series position",
     SERIES + 'result = Append(g,41,"last");', r"Append.*(position|scalar)"),
    ("ChangeGroupType rejects the wrong number of series positions",
     NAMED + 'result = ChangeGroupType(g,"series",{1 2 3});', r"ChangeGroupType.*list of 2 scalars"),
    ("Mark rejects an absent component",
     FIELD + 'result = Mark(f,"absent");', r"Mark.*absent"),
    ("Mark rejects a second mark with saved data already present",
     WITH_EXTRA + 'h = Mark(f,"sample"); result = Mark(h,"aux");', r"Mark.*saved data"),
    ("Rename rejects an absent source component",
     FIELD + 'result = Rename(f,"absent","sample");', r"Rename.*absent"),
    ("Remove rejects a nonstring component list",
     FIELD + 'result = Remove(f,{1 2});', r"Remove.*(name|string)"),
    ("Options rejects a nonstring attribute name",
     FIELD + 'result = Options(f,17,"sample");', r"Options.*attribute name"),
]
