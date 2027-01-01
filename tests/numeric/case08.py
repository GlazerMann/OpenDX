"""[VECTORS] Stabilize module vector lengths and unit directions."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/dxmods/vectors.c").read_text()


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


code = 'typedef struct {float x,y,z;} Vector; typedef int Error;\n#define OK 1\n#define ERROR 0\n'
for dim in ('2', '3'):
    for op in ('length', 'normalize'):
        code += part(('float' if op=='length' else 'Error ')+'\n_dxfvector_'+op+'_'+dim+'D(', '\n}')+'\n}\n'
probe(code+'int main(void){Vector v={FLT_MAX,FLT_MAX,0},u; assert(_dxfvector_normalize_3D(&v,&u)&&fabs(u.x-.70710678)<1e-6);v.x=1e-30f;v.y=0;assert(_dxfvector_length_2D(&v)==v.x);}')
