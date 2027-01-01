"""[COMPUTE] Use principal branches for complex asin and acos."""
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
z=_dxfComputeAcosComplexFloat((complexFloat){1,-1});assert(fabs(z.r-.904556894)<1e-6 && fabs(z.i-1.06127506)<1e-6);z=_dxfComputeAsinComplexFloat((complexFloat){0,4096});assert(fabs(z.i-9.01091336)<1e-6);
}
''')
