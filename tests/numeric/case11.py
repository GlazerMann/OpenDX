"""[NORMALS] Widen regular grid normal calculation."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/dxmods/_normals.c").read_text()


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


fragment = 'if (pDim == 3)\n    {\n\tx = (double)vectors[0][1]*vectors[1][2] - (double)vectors[0][2]*vectors[1][1];\n\ty = (double)vectors[0][2]*vectors[1][0] - (double)vectors[0][0]*vectors[1][2];\n\tz = (double)vectors[0][0]*vectors[1][1] - (double)vectors[0][1]*vectors[1][0];\n    }\n    else\n    {\n\tx = 0.0;\n\ty = 0.0;\n\tz = (double)vectors[0][0]*vectors[1][1] - (double)vectors[0][1]*vectors[1][0];\n    }\n\n    d = x*x + y*y + z*z;\n    if (d != 0.0)\n    {\n\td = 1.0 / sqrt(d);\n\n\tnorm[0] = x * d;\n\tnorm[1] = y * d;\n\tnorm[2] = z * d;\n    }\n    else norm[0] = norm[1] = norm[2] = 0.0;'
assert fragment in source
probe('\nint main(void){\nfloat a[]={1e10f,0,0},b[]={0,1e10f,0},*vectors[]={a,b},norm[3];int pDim=3; double x,y,z,d;\n' + fragment + '\nassert(norm[2]==1);\n}\n', cpp=False)
