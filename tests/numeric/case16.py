"""[RENDER] Preserve view axes during renormalization."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/hwrender/hwMatrix.c").read_text()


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


fragment = 'len = hypot(hypot(m[0][2], m[1][2]), m[2][2]);\n  if (len == 0) return;\n  z[0] = m[0][2] / len ;\n  z[1] = m[1][2] / len ;\n  z[2] = m[2][2] / len ;'
assert fragment in source
probe('\nvoid check(void){\nfloat m[4][4]={{0}};m[2][2]=1e-30f;double len,z[3];\n' + fragment + '\nassert(z[2]==1);} int main(void){check();\n}\n', cpp=False)
