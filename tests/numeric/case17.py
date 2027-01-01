"""[RENDER] Normalize stereo camera directions in double."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/hwrender/hwDraw.c").read_text()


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


fragment = 'x = (double)CURRENT_TO[0] - CURRENT_FROM[0];\n    y = (double)CURRENT_TO[1] - CURRENT_FROM[1];\n    z = (double)CURRENT_TO[2] - CURRENT_FROM[2];\n    d = sqrt(x*x + y*y + z*z);\n    if (d == 0) return ERROR;\n    zaxis[0] = x/d;\n    zaxis[1] = y/d;\n    zaxis[2] = z/d;'
assert fragment in source
probe('\nint main(void){\nenum {ERROR=1};float CURRENT_TO[]={1e20f,0,0},CURRENT_FROM[]={0,0,0},zaxis[3]; double x,y,z,d;\n' + fragment + '\nassert(zaxis[0]==1);\n}\n', cpp=False)
