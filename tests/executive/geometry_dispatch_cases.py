# SPDX-License-Identifier: MIT
"""Exercise alternate geometry, sampling, and image composition functions."""

from topology_variant_cases import (
    FACE_INDEX, POLYGON_VERTICES, POLYLINE_INDEX, POLYLINE_POINTS, indexed_geometry,
)
from interpolation_cases import READ, mesh_file


GEOMETRY_DISPATCH_CASES = []

for label, vertices in (
    ("2D", POLYGON_VERTICES),
    ("3D", [(x, y, 2) for x, y in POLYGON_VERTICES]),
):
    files = {"mesh.dx": indexed_geometry(vertices, FACE_INDEX)}
    in_domain = (
        '(($0.x>=0)&&($0.x<=6)&&($0.y>=0)&&($0.y<=5)'
        '&&!(($0.x>2)&&($0.x<4)&&($0.y>1)&&($0.y<3)))'
        '||(($0.x>=8)&&($0.x<=11)&&($0.y>=0)&&($0.y<=2))'
    )
    for density in (14, 45):
        GEOMETRY_DISPATCH_CASES.append((
            f"Sample stays within the {label} faces and outside the hole at density {density}",
            READ + f' points = Sample(field,{density}); p = Extract(points,"positions");'
            f' mask = Compute("{in_domain}",p); result = Statistics(mask);', (1,), files,
        ))
    if label == "3D":
        GEOMETRY_DISPATCH_CASES.append((
            "Normals computes unit face normals for polygons with inner loops",
            READ + ' shading = Normals(field,"faces"); n = Extract(shading,"normals");'
            ' lengths = Compute("mag($0)",n); signs = Compute("abs($0.z)",n);'
            ' a = Statistics(lengths); b = Statistics(signs); result = List(a,b);', (1, 1), files,
        ))

    points = POLYLINE_POINTS if label == "2D" else [(x, y, 2) for x, y in POLYLINE_POINTS]
    lines = {"mesh.dx": indexed_geometry(points, POLYLINE_INDEX)}
    line_domain = (
        '(($0.x>=0)&&($0.x<=3)&&(abs($0.y)<0.001))'
        '||((abs($0.x-3)<0.001)&&($0.y>=0)&&($0.y<=4))'
        '||((abs($0.x-10)<0.001)&&($0.y>=0)&&($0.y<=5))'
    )
    for density in (13, 37):
        GEOMETRY_DISPATCH_CASES.append((
            f"Sample stays on the segments of {label} polylines at density {density}",
            READ + f' points = Sample(field,{density}); p = Extract(points,"positions");'
            f' mask = Compute("{line_domain}",p); result = Statistics(mask);', (1,), lines,
        ))
    for module, command in (
        ("Tube", 'Tube(field,0.5,8,"flat")'),
        ("Ribbon", 'Ribbon(field,0.5)'),
    ):
        GEOMETRY_DISPATCH_CASES.append((
            f"{module} creates a surface for disconnected {label} polylines",
            READ + f' surface = {command}; result = Inquire(surface,"is surface");', (1,), lines,
        ))

for source, expression, expected in (
    ("lines", 'n = Isosurface(field,16,flag=0); p = Extract(n,"positions"); result = Select(p,0);', (3,)),
    ("triangles", 'n = Normals(field,"positions"); v = Extract(n,"normals");'
     ' z = Compute("abs($0.z)",v); result = Statistics(z);', (1,)),
):
    GEOMETRY_DISPATCH_CASES.append((
        f"Geometry dispatch processes explicit {source}",
        READ + expression, expected, {"mesh.dx": mesh_file(source,"float")},
    ))

# Use every pixel, so these tests catch mistakes in both the RGB key and the
# per-pixel matte. The raw files have one row and need no orientation change.
IMAGES = (
    'a = ReadImage("overlay.rgb","rgb",width=3,height=1,colortype="float");'
    ' b = ReadImage("base.rgb","rgb",width=3,height=1,colortype="float");'
)
PIXELS = {
    "overlay.rgb": bytes((255, 0, 0, 255, 0, 0, 255, 0, 0)),
    "base.rgb": bytes((0, 255, 0, 0, 0, 255, 0, 255, 0)),
}
for color in ('"green"', "[0 1 0]"):
    GEOMETRY_DISPATCH_CASES.append((
        f"Overlay replaces keyed pixels selected by {color}",
        IMAGES + f' combined = Overlay(a,b,{color}); result = Extract(combined,"colors");',
        (1, 0, 0, 0, 0, 1, 1, 0, 0), PIXELS,
    ))
for mask, expected in (
    ("{0.0 0.5 1.0}", (0, 1, 0, 0.5, 0, 0.5, 1, 0, 0)),
    ("{1.0 0.25 0.0}", (1, 0, 0, 0.25, 0, 0.75, 0, 1, 0)),
):
    GEOMETRY_DISPATCH_CASES.append((
        f"Overlay applies a distinct matte weight per pixel with {mask}",
        IMAGES + f' matte = Replace({mask},b); combined = Overlay(a,b,matte);'
        ' result = Extract(combined,"colors");', expected, PIXELS,
    ))
