"""[FILTER] Widen convolution samples and sums."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/filter.c']
s = (root / paths[0]).read_text()


def part(a, b=None):
    start = s.index(a)
    return s[start:s.index(b, start) if b else None]


def probe(body, pre=""):
    headers = "#include <assert.h>\n#include <math.h>\n#include <stdint.h>\n#include <stdlib.h>\n"
    with tempfile.TemporaryDirectory() as folder:
        exe = Path(folder) / "probe"
        subprocess.run([os.getenv("CC", "cc"), "-std=gnu99", "-x", "c", "-", "-lm", "-o", str(exe)],
                       input=headers + pre + "\nint main(void){\n" + body + "\n}\n", text=True, check=True)
        subprocess.run([exe], check=True)


assert "double\t\trow0" in s
probe("""double a[]={100000001,100000000},b;float coeff[]={1,-1},*fval;int offsets[]={0,1},*offset,i,j,k,from=0,to=1;
struct {int size,fsize;float *filter;int *offsets;struct {double *d;} src,dst;} input={1,2,coeff,offsets,{a},{&b}};
double sum; LOOP(d,double);assert(b==1);""",part("#define LOOP(_L,_TYPE)", "/* CONVOLUTION WITH CLAMPING"))
