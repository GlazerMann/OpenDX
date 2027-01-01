"""[HDF5] Validate derived grid origin and spacing."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "dxhdf5/dxhdf5base/DhH5FieldFile.cpp").read_text()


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


probe('''#include <limits>
#include <cmath>
#define DhDXException(a,b) 1
void check(double origin,double delta){
''' + part('const double limit = std::numeric_limits<float>', 'slabOrigin[i] =') + '''
}
int main(){check(1,1);check(0,0);int errors=0;
try{check(1e40,1);}catch(int){++errors;}
try{check(0,1e-60);}catch(int){++errors;}
assert(errors==2);}''',cpp=True)
