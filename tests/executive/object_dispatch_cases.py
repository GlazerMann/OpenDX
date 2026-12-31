# SPDX-License-Identifier: MIT
"""Exercise native object serialization and queries on wrapped data."""

from topology_variant_cases import two_cell_mesh


OBJECT_DISPATCH_CASES = []
OBJECT_DISPATCH_ERRORS = []
FIELD = 'f = Construct([0],[2],[4],{7 11 19 29});'
CAMERA = 'o = Camera([1 2 3],[1 2 13],12,48,0.5,background=[0.125 0.25 0.5]'
for layout in ("dx text follows", "dx msb binary", "dx lsb binary follows"):
    transfer = (
        f' Export(o,"snapshot.dx","{layout}");'
        ' imported = Import("snapshot.dx",format="dx");'
    )
    for label, setup, expression, expected in (
        ("string payload", 'o = "measurement";', 'result = imported;', "measurement"),
        ("orthographic view and background", CAMERA + ');',
         'w = Inquire(imported,"camera width"); p = Inquire(imported,"camera to");'
         ' rgb = Inquire(imported,"camera background");'
         ' triplet = Compute("[$0,$0,$0]",w); result = List(triplet,p,rgb);',
         (12, 12, 12, 1, 2, 3, 0.125, 0.25, 0.5)),
        ("perspective projection", CAMERA + ',perspective=1,angle=45);',
         'a = Inquire(imported,"camera angle"); b = Inquire(imported,"camera resolution");'
         ' result = List(a,b);', (45, 48)),
        ("ambient light", 'o = AmbientLight([0.125 0.25 0.5]);',
         'result = Inquire(imported,"is light");', (1,)),
        ("world-relative light", 'o = Light([0 3 4],[0.125 0.25 0.5],0);',
         'result = Inquire(imported,"is light");', (1,)),
        ("camera-relative light", 'o = Light([0 3 4],[0.125 0.25 0.5],1);',
         'result = Inquire(imported,"is light");', (1,)),
        ("transformed field", FIELD + 'o = Translate(f,[2 3 4]);',
         'scene = Inquire(imported,"apply transform"); positions = Extract(scene,"positions");'
         ' result = Select(positions,{0 3});', (2, 3, 4, 8, 3, 4)),
        ("clipped field", FIELD + 'o = ClipPlane(f,[3 0 0],[1 0 0]);',
         'scene = Inquire(imported,"clipped object"); result = Extract(scene);', (7, 11, 19, 29)),
    ):
        OBJECT_DISPATCH_CASES.append((
            f"Native {layout} round trip preserves {label}", setup + transfer + expression, expected,
        ))

    for frame, position in enumerate(("world", "viewport", "pixel", "stationary")):
        for depth, expected in (("behind", -1), ("inside", 0), ("infront", 1)):
            source = (
                'object 1 class string "label"\n'
                f'object 2 class screen {position} {depth} of 1\nend\n'
            )
            OBJECT_DISPATCH_CASES.append((
                f"Native {layout} round trip preserves {position} screen depth {depth}",
                'o = Import("screen.dx",format="dx");' + transfer
                + ' frame = Inquire(imported,"screen position"); z = Inquire(imported,"screen depth");'
                ' child = Inquire(imported,"screen object"); result = Format("%d:%d:%s",frame,z,child);',
                f"{frame}:{expected}:label", {"screen.dx": source},
            ))

NAMED = 'g = CollectNamed(7,"north",11,"west",19,"south",29,"east");'
SERIES = 'g = CollectSeries(7,0.5,11,1.5,19,3.25,29,7.0);'
for selector, tags, names in (
    ("1", (0.5, 3.25, 7), "north south east"),
    ("{2 0}", (1.5, 7), "west east"),
    ("{1 1 3}", (0.5, 3.25), "north south"),
):
    prefix = f' chosen = Select(g,{selector},except=1);'
    OBJECT_DISPATCH_CASES += [
        (f"Select preserves remaining series positions when omitting {selector}", SERIES + prefix
         + ' result = Inquire(chosen,"series positions");', tags),
        (f"Select preserves remaining named member order when omitting {selector}", NAMED + prefix
         + ' names = Inquire(chosen,"member names"); result = Format("%s",names);', names),
    ]

OBJECT_DISPATCH_CASES += [
    ("Inquire returns named group members in insertion order",
     NAMED + 'p = Inquire(g,"member names"); a = Select(p,0); b = Select(p,3);'
     ' result = Format("%s:%s",a,b);', "north:east"),
    ("Inquire enumerates the components of a field",
     FIELD + ' names = Inquire(f,"component names"); result = Select(names,0);', "positions"),
    ("Inquire counts all data when an invalidity mask is absent",
     FIELD + 'a = Inquire(f,"valid count"); b = Inquire(f,"invalid count"); result = List(a,b);', (4, 0)),
    ("Inquire follows a position-dependent validity mask",
     FIELD + 'masked = Include(f,10,20,cull=0,pointwise=1);'
     ' a = Inquire(masked,"valid count"); b = Inquire(masked,"invalid count"); result = List(a,b);', (2, 2)),
]

MESH_WITH_CELL_DATA = two_cell_mesh(2, True, 0).replace(
    'object "mesh" class field',
    'object "data" class array type float rank 0 items 2 data follows\n7 11\n'
    'attribute "dep" string "connections"\nobject "mesh" class field\ncomponent "data" value "data"',
)
OBJECT_DISPATCH_CASES.append((
    "Inquire follows a connection-dependent validity mask",
    'f = Import("mesh.dx",format="dx"); a = Inquire(f,"valid count");'
    ' b = Inquire(f,"invalid count"); result = List(a,b);', (1, 1), {"mesh.dx": MESH_WITH_CELL_DATA},
))
for name, source in (
    ("generic group", NAMED),
    ("series", SERIES),
):
    OBJECT_DISPATCH_ERRORS.append((
        f"Select rejects an out-of-range omitted index for a {name}",
        source + 'result = Select(g,{1 5},except=1);', r"Select.*between",
    ))


# Combine mutation, ordered selection and serialization into user-visible
# operations. Check actual values and tags, not just object class.
for layout in ("dx text follows", "dx msb binary", "dx lsb binary follows"):
    for label, setup, expression, expected in (
        ("named group values", NAMED,
         'a = Select(imported,"west"); b = Select(imported,"east"); result = List(a,b);',
         (11, 29)),
        ("named group order", NAMED,
         'names = Inquire(imported,"member names"); a = Select(names,1); b = Select(names,2);'
         ' result = Format("%s:%s",a,b);', "west:south"),
        ("series positions", SERIES,
         'result = Inquire(imported,"series positions");', (0.5, 1.5, 3.25, 7)),
        ("series member values", SERIES,
         'a = Select(imported,0); b = Select(imported,3); result = List(a,b);', (7, 29)),
    ):
        OBJECT_DISPATCH_CASES.append((
            f"collection feature: {label} after {layout} round trip",
            setup + f' Export(g,"group.dx","{layout}"); imported = Import("group.dx",format="dx");'
            + expression, expected,
        ))

OBJECT_DISPATCH_CASES += [
    ("collection feature: select and reorder named members",
     NAMED + 'chosen = Select(g,{"east" "north"});'
     ' a = Select(chosen,0); b = Select(chosen,1); result = List(a,b);', (29, 7)),
    ("collection feature: append then select by name",
     NAMED + 'h = Append(g,53,"center"); a = Select(h,"center");'
     ' b = Inquire(h,"member count"); result = List(a,b);', (53, 5)),
    ("collection feature: original series keeps its positions after retagging",
     SERIES + 'h = ChangeGroupType(g,"series",{2.0 4.0 6.0 8.0});'
     ' a = Inquire(g,"series positions"); b = Inquire(h,"series positions"); result = List(a,b);',
     (0.5, 1.5, 3.25, 7, 2, 4, 6, 8)),
    ("collection feature: converting named group to series retains members",
     NAMED + 'h = ChangeGroupType(g,"series",{0.5 1.5 2.5 3.5});'
     ' a = Select(h,0); b = Select(h,3); result = List(a,b);', (7, 29)),
]
