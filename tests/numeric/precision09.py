"""[FILTER] Preserve exact median and rank values."""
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


probe("""double a[]={16777216,16777217,16777218},b,_sort[3];int offsets[]={0,1,2},i,j,k,from=0,to=1;
struct {int size,fsize;float rvalue;int *offsets;struct {double *d;} src,dst;} input={1,3,1,offsets,{a},{&b}};
RVLOOP(d,double);assert(b==16777217);""","#define TRUE 1\n#define FALSE 0\n"+part("#define\tRVLOOP","#define ERLOOP"))
