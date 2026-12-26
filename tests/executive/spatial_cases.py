# SPDX-License-Identifier: MIT
"""Analytic checks for interpolation, picking, flow and software rendering."""

from advanced_cases import POINTS, RECTANGLE, VOLUME
from pipeline_cases import FLOW, SURFACE


# All meshes in each family represent the same affine scalar function.
# Compare interpolated values against that function at interior positions.
PLANES = (
    ("quads", RECTANGLE + ' mesh = field;'),
    ("triangles", RECTANGLE + ' mesh = Refine(field,"triangles");'),
    ("refined quads", RECTANGLE + ' mesh = Refine(field,1);'),
    ("refined triangles", RECTANGLE + ' t = Refine(field,"triangles"); mesh = Refine(t,1);'),
    ("explicit quads", RECTANGLE + ' mesh = Isolate(field,1.0);'),
)
SOLIDS = (
    ("cubes", VOLUME + ' mesh = field;'),
    ("tetrahedra", VOLUME + ' mesh = Refine(field,"tetrahedra");'),
    ("refined cubes", VOLUME + ' mesh = Refine(field,1);'),
    ("refined tetrahedra", VOLUME + ' t = Refine(field,"tetrahedra"); mesh = Refine(t,1);'),
    ("explicit cubes", VOLUME + ' mesh = Isolate(field,1.0);'),
)
INTERPOLATION = [
    (f"map {kind} at ({x}, {y})",
     setup + f' result = Map([{x} {y}],mesh);', (2*x + y,))
    for kind, setup in PLANES
    for x, y in ((0.25, 0.5), (1.5, 2.25), (0.75, 4.5), (1.75, 5.25))
] + [
    (f"map {kind} at ({x}, {y}, {z})",
     setup + f' result = Map([{x} {y} {z}],mesh);', (x + y + z,))
    for kind, setup in SOLIDS
    for x, y, z in ((0.25, 0.5, 1.5), (1.5, 2.25, 0.75),
                    (0.75, 1.25, 3.5), (1.75, 2.5, 3.25))
] + [
    (f"map scattered triangle data at ({x}, {y})",
     POINTS + f' mesh = Connect(field); result = Map([{x} {y}],mesh);', (1 + x + 2*y,))
    for x, y in ((0.25, 0.5), (1.75, 0.5), (0.5, 1.75), (1.25, 1.5))
] + [
    (f"map {kind} vector data keeps component order",
     setup + ' p = Extract(mesh,"positions"); v = Compute("[$0.z,2*$0.y,-$0.x]",p);'
     ' table = Replace(v,mesh); result = Map({[0.5 1 2] [1.25 2 3]},table);',
     (2, 2, -0.5, 3, 4, -1.25))
    for kind, setup in SOLIDS
]


# The orthographic camera spans eight units over 64 pixels. Screen y
# increases downwards. The surface has data 2*x+y and lies in the z=0 plane.
CAMERA = ' cam = Camera([1 3 0],[1 3 10],8,64,1);'
FACES = (
    ("quad", ' mesh = field;'),
    ("triangle", ' mesh = Refine(field,"triangles");'),
    ("group", ' mesh = CollectNamed(field,"surface");'),
    ("isolated", ' mesh = Isolate(field,1.0);'),
)
PICKS = [
    (f"pick {kind} {component} at screen ({u}, {v})",
     SURFACE + CAMERA + mesh +
     f' hit = Pick(locations=[{u} {v}],object=mesh,camera=cam,interpolate=2);'
     f' result = Extract(hit,"{component}");',
     (x, y, 0) if component == "positions" else (2*x + y,))
    for kind, mesh in FACES
    for u, v in ((28, 20), (36, 28), (30, 38), (35, 48))
    for x, y in [(1 + (u-32)/8, 3 + (32-v)/8)]
    for component in ("positions", "data")
] + [
    (f"pick {kind} misses outside the surface",
     SURFACE + CAMERA + mesh +
     ' hit = Pick(locations=[4 4],object=mesh,camera=cam); result = Inquire(hit,"is empty");',
     (1,))
    for kind, mesh in FACES
] + [
    (f"perspective pick center of {kind}",
     SURFACE + mesh + ' cam = Camera([1 2 0],[1 2 10],8,64,1,perspective=1,angle=45);'
     ' hit = Pick(locations=[32 32],object=mesh,camera=cam); result = Extract(hit,"positions");',
     (1, 2, 0))
    for kind, mesh in FACES
] + [
    (f"pick overlapping surfaces with first={first}",
     SURFACE + CAMERA + ' front = Translate(field,[0 0 1]); scene = Collect(field,front);'
     f' hit = Pick(locations=[36 28],first={first},object=scene,camera=cam);'
     ' result = Inquire(hit,"positions counts");', (count,))
    for first, count in ((0, 2), (1, 1))
] + [
    ("pick closest vertex data on a quad", SURFACE + CAMERA +
     ' hit = Pick(locations=[38 30],object=field,camera=cam,interpolate=1);'
     ' result = Extract(hit);', (7,)),
    ("pick multiple points in request order", SURFACE + CAMERA +
     ' hit = Pick(locations={[28 20] [36 28]},object=field,camera=cam);'
     ' result = Extract(hit,"positions");', (0.5, 4.5, 0, 1.5, 3.5, 0)),
]


# For constant unit velocity, x(t)=x(0)+t and both transverse coordinates
# stay fixed. Check the endpoints independently of the integration step.
TRACES = [
    (f"streakline {kind} {label} over {duration} at step {step}",
     FLOW + mesh + f' series = CollectSeries(mesh,0.0,mesh,{duration});'
     f' lines = Streakline(NULL,series,[0.125 0.25 0.75],stepscale={step});'
     ' line = Select(lines,0); segment = Select(line,0);' + check, expected)
    for kind, mesh in (("regular", ' mesh = field;'),
                       ("tetrahedral", ' mesh = Refine(field,"tetrahedra");'))
    for duration in (0.25, 0.5)
    for step in (0.1, 0.2)
    for label, check, expected in (
        ("extent", ' p = Extract(segment,"positions"); x = Compute("$0.x",p);'
         ' mean,sd,var,lo,hi = Statistics(x); result = List(lo,hi);', (0.125, 0.125 + duration)),
        ("transverse drift", ' p = Extract(segment,"positions");'
         ' e = Compute("abs($0.y-0.25)+abs($0.z-0.75)",p); result = Statistics(e);', (0,)),
        ("velocity", ' v = Extract(segment); e = Compute("mag($0-[1,0,0])",v);'
         ' result = Statistics(e);', (0,)),
    )
]


# Check actual pixels on a black background. A single layer with opacity a
# contributes a times its RGB value. Sample away from edges and diagonals.
PIXELS = [
    (f"render {kind} {color} with opacity {alpha}",
     SURFACE + CAMERA + mesh + f' painted = Color(mesh,"{color}",{alpha});'
     ' im = Render(painted,cam); pixels = Extract(im,"colors");'
     ' result = Select(pixels,{0 1828});', (0, 0, 0) + tuple(alpha*c for c in rgb))
    for kind, mesh in FACES[:2]
    for color, rgb in (("red", (1, 0, 0)), ("green", (0, 1, 0)), ("blue", (0, 0, 1)))
    for alpha in (0.25, 0.5, 0.75, 1.0)
] + [
    (f"volume render {kind} emits only {color} inside the projected box",
     setup + f' painted = Color(mesh,"{color}",0.5);'
     ' cam = Camera([1 1.5 2],[1 1.5 12],6,32,1); im = Render(painted,cam);'
     ' pixels = Extract(im,"colors"); samples = Select(pixels,{0 528});'
     ' result = Compute("[$0.x>0,$0.y>0,$0.z>0]",samples);', (0, 0, 0) + rgb)
    for kind, setup in SOLIDS[:4]
    for color, rgb in (("red", (1, 0, 0)), ("green", (0, 1, 0)), ("blue", (0, 0, 1)))
]


PARTITIONS = [
    (f"partition {kind} into {count} parts preserves {measure}",
     setup + f' parts = Partition(mesh,{count},1); result = Measure(parts,"{measure}");',
     (expected,))
    for meshes, measure, expected in ((PLANES, "area", 12), (SOLIDS, "volume", 24))
    for kind, setup in meshes
    for count in (2, 4)
] + [
    (f"partitioned {kind} gradient is uniform",
     setup + ' parts = Partition(mesh,2,1); grad = Gradient(parts);'
     ' e = Compute("mag($0-[1,1,1])",grad); result = Statistics(e);', (0,))
    for kind, setup in SOLIDS[:4]
]


# An axis-aligned section of a 2 x 3 x 4 brick is a rectangle. Check
# its area as well as the affine signal on the resulting irregular grid.
SECTIONS = [
    (f"{kind} section normal to {axis} verifies {label}",
     setup + f' plane = MapToPlane(mesh,[0.75 1.25 2.25],{normal});' + check, expected)
    for kind, setup in SOLIDS
    for axis, normal, area in (("x", "[1 0 0]", 12), ("y", "[0 1 0]", 8), ("z", "[0 0 1]", 6))
    for label, check, expected in (
        ("area", ' result = Measure(plane,"area");', (area,)),
        ("data", ' p = Extract(plane,"positions"); v = Extract(plane);'
         ' e = Compute("abs($0.x+$0.y+$0.z-$1)",p,v); result = Statistics(e);', (0,)),
    )
] + [
    (f"{kind} contour at {level} preserves the level set",
     setup + f' contour = Isosurface(mesh,{level}); p = Extract(contour,"positions");'
     f' e = Compute("abs(2*$0.x+$0.y-{level})",p); result = Statistics(e);', (0,))
    for kind, setup in PLANES
    for level in (1.25, 4.75, 8.25)
] + [
    (f"{kind} isosurface at {level} has the expected intercept triangle area",
     setup + f' surface = Isosurface(mesh,{level},flag=0); result = Measure(surface,"area");',
     (3**0.5 * level**2 / 2,))
    for kind, setup in SOLIDS
    for level in (0.5, 1.5)
] + [
    (f"{kind} bands preserve total area with {mode} remapping",
     setup + f' bands = Band(mesh,{{1.25 4.75 8.25}},remap="{mode}");'
     ' result = Measure(bands,"area");', (12,))
    for kind, setup in PLANES
    for mode in ("original", "low", "high")
]


# At y=28 the two sample pixels project to x=0.5 and x=1.5.
CLIPPING = [
    (f"clip {kind} to {side} half of the image",
     SURFACE + CAMERA + mesh + ' painted = Color(mesh,"red");'
     f' clipped = ClipBox(painted,{corners}); im = Render(clipped,cam);'
     ' pixels = Extract(im,"colors"); result = Select(pixels,{1820 1828});', expected)
    for kind, mesh in FACES
    for side, corners, expected in (
        ("left", "{[-1 -1 -1] [1 7 1]}", (1, 0, 0, 0, 0, 0)),
        ("right", "{[1 -1 -1] [3 7 1]}", (0, 0, 0, 1, 0, 0)),
    )
]


SPATIAL_CASES = INTERPOLATION + PICKS + TRACES + PIXELS + PARTITIONS + SECTIONS + CLIPPING
