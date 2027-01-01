"""[MEASURE] Widen line segment distance calculations."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/dxmods/measure.c").read_text()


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


fragment = 'xdiff = (double)pPtr[0] - qPtr[0];\n\tydiff = (double)pPtr[1] - qPtr[1];\n\n\t*m++ = sqrt(xdiff*xdiff + ydiff*ydiff);'
assert fragment in source
probe('\nint main(void){\nfloat pPtr[]={1e20f,0},qPtr[]={0,0},out,*m=&out;double xdiff,ydiff;\n' + fragment + '\nassert(out==pPtr[0]);\n}\n', cpp=False)
