"""[COMPUTE] Preserve complex arctangent poles."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/dxmods/_compcmplx.c").read_text()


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


code = source[source.index('complexFloat\n_dxfComputeAddComplexFloat'):]
probe('''typedef struct {float r,i;} complexFloat;
#define REAL(z) ((z).r)
#define IMAG(z) ((z).i)
#include <complex.h>
''' + code + '''
int main(void){complexFloat z;
for(int i=-1;i<=1;i+=2){z=_dxfComputeAtanComplexFloat((complexFloat){0,i});assert(isinf(z.i) && i*z.i>0);}
}
''')
