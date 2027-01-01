"""[AUTOGRID] Preserve grid resolution across physical scales."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/dxmods/autoregrid.c").read_text()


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


fragment = 'nz_float = numitems*DZ*DZ/(DX*DY);\n      nz_float = cbrt(nz_float);\n      ny_float = nz_float*(DY/DZ);\n      nx_float = ny_float*(DX/DY);'
assert fragment in source
probe('\nint main(void){\ndouble DX=1e20,DY=DX,DZ=DX;int numitems=1000;double nx_float, ny_float, nz_float;\n' + fragment + '\nassert(fabs(nx_float-10)<1e-9);\n}\n', cpp=False)
