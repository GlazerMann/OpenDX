"""[SAMPLE] Widen grid ratios and round sample counts after division."""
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


fragment = 'oCounts[1] = (int)(((double)nSamples / oCounts[0]) + 0.5);'
assert fragment in source
probe('\nint main(void){\nint nSamples=11,oCounts[]={3,0};\n' + fragment + '\nassert(oCounts[1]==4);\n}\n', cpp=False)
