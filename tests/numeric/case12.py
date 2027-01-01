"""[SAMPLE] Count each grid axis once in line sampling."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/dxmods/_sample.c").read_text()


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


fragment = 'oCounts[0] = nSamples * (l[0] / (l[0] + l[1]));\n\t\t    oCounts[1] = nSamples * (l[1] / (l[0] + l[1]));'
assert fragment in source
probe('\nint main(void){\ndouble l[]={3,1}; int nSamples=100,oCounts[2];\n' + fragment + '\nassert(oCounts[0]==75 && oCounts[1]==25);\n}\n', cpp=False)
