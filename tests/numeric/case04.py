"""[LIBDX] Accumulate affine transforms in double."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/libdx/v3.c").read_text()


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


code = source[source.index('#ifdef Neg3'):]
probe('''typedef struct {float x,y,z;} Point3;
typedef struct {float A[3][3],b[3];} Matrix3;
#define STATIC static
#define c1 x
#define c2 y
#define c3 z
#define Length3 length
#define Normalize3 norm
#define Apply3 apply
#define Invert3 inverse
#define Dot3 dot
#define Cross3 cross
''' + code + '''
int main(void){
Matrix3 m={{{2,0,0},{-2,1,0},{0}},{1,0,0}};assert(apply((Point3){FLT_MAX,FLT_MAX,0},m).x==1);
}
''')
