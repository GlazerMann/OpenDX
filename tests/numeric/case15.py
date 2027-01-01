"""[GEOMETRY] Stabilize Tube and Streamline perpendicular frames."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/dxmods/streamline.c").read_text()


def part(start, end):
    first = source.index(start)
    return source[first:source.index(end, first + len(start))]


def probe(code, cpp=False):
    with tempfile.TemporaryDirectory() as directory:
        exe = Path(directory) / "probe"
        compiler = os.environ.get("CXX", "c++") if cpp else os.environ.get("CC", "cc")
        headers = "#include <math.h>\n#include <float.h>\n#include <assert.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
        subprocess.run([compiler, "-std=c++17" if cpp else "-std=c99", "-x",
                        "c++" if cpp else "c", "-", "-lm", "-o", str(exe)],
                       input=headers + code, text=True, check=True)
        subprocess.run([str(exe)], check=True)


fragment = '/* Preserve the existing frame orientation. Normalize before\n         * storing the potentially large perpendicular component. */\n        double nx = 1, ny = 1, nz = 1, length;\n        if (v->z != 0)\n            nz = -((double)v->x + v->y) / v->z;\n        else if (v->y != 0)\n            ny = -((double)v->x + v->z) / v->y;\n        else\n            return ERROR;\n        length = hypot(hypot(nx, ny), nz);\n        n->x = nx / length;\n        n->y = ny / length;\n        n->z = nz / length;'
assert fragment in source
probe('\nint main(void){\nenum {ERROR=1};struct vec {float x,y,z;} a={1,0,1e-25f},b,*v=&a,*n=&b;\n' + fragment + '\nassert(n->z==-1 && n->x>0);\n}\n', cpp=False)
