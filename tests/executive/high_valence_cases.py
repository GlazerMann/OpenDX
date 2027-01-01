# SPDX-License-Identifier: MIT
"""Exercise irregular meshes with more contributions than an 8-bit count."""

from math import cos, sin, tau

COUNTS = (3, 127, 128, 255, 256, 257)
READ = 'field = Import("fan.dx", format="dx"); '


def fan_file(n, connection_data=False):
    # Each tetrahedron occupies one sector around the z axis. Every
    # tetrahedron shares vertices 0 and 1; adjacent sectors share a face.
    points = [(0, 0, 0), (0, 0, 1)] + [
        (cos(tau * i / n), sin(tau * i / n), 0) for i in range(n)
    ]
    cells = [(0, 1, i + 2, (i + 1) % n + 2) for i in range(n)]
    values = [2 + i % 3 for i in range(n)] if connection_data else [
        x + 2 * y + 3 * z for x, y, z in points
    ]

    def rows(items):
        return "\n".join(" ".join(str(x) for x in row) for row in items)

    dep = "connections" if connection_data else "positions"
    return f'''object "positions" class array type float rank 1 shape 3 items {len(points)} data follows
{rows(points)}
object "connections" class array type int rank 1 shape 4 items {n} data follows
{rows(cells)}
attribute "element type" string "tetrahedra"
attribute "ref" string "positions"
object "data" class array type float rank 0 items {len(values)} data follows
{" ".join(str(v) for v in values)}
attribute "dep" string "{dep}"
object "field" class field
component "positions" value "positions"
component "connections" value "connections"
component "data" value "data"
end
'''


HIGH_VALENCE_CASES = [
    (f"high-valence Post with {n} incident tetrahedra",
     READ + 'posted = Post(field,"positions"); data = Extract(posted); result = Select(data,{0 1});',
     (sum(2 + i % 3 for i in range(n)) / n,) * 2,
     {"fan.dx": fan_file(n, connection_data=True)})
    for n in COUNTS
]

HIGH_VALENCE_CASES += [
    (f"high-valence Gradient with {n} incident tetrahedra",
     READ + 'g = Gradient(field); data = Extract(g); result = Select(data,{0 1});',
     (1, 2, 3) * 2, {"fan.dx": fan_file(n)})
    for n in COUNTS
]

DIVCURL_SETUP = (
    READ + 'p = Extract(field,"positions");'
    ' v = Compute("[-$0.y,$0.x,$0.z]",p); vector = Replace(v,field);'
    ' d,c = DivCurl(vector);'
)

HIGH_VALENCE_CASES += [
    (f"high-valence DivCurl divergence with {n} incident tetrahedra",
     DIVCURL_SETUP + ' data = Extract(d); result = Select(data,{0 1});',
     (1, 1), {"fan.dx": fan_file(n)})
    for n in COUNTS
]

# The narrow tetrahedral sectors introduce floating-point cancellation in the
# curl calculation. Test both vertices against a local vector-error bound of
# 1e-4 (well below a counter-overflow error), without weakening other tests.
HIGH_VALENCE_CASES += [
    (f"high-valence DivCurl curl with {n} incident tetrahedra",
     DIVCURL_SETUP + ' data = Extract(c); samples = Select(data,{0 1});'
     ' Echo("high-valence curl",samples);'
     ' result = Compute("mag($0-[0,0,2])<=0.0001",samples);',
     (1, 1), {"fan.dx": fan_file(n)})
    for n in COUNTS
]
