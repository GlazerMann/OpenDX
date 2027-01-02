"""[BSPLINE] Sample the full closed parameter interval."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/bspline.c']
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


probe("""float p[]={3,100000},point[1];int numitems=2,order=2,dim=1;double u;
for(int newnumitems=1;newnumitems<=3;newnumitems++)for(int i=0;i<newnumitems;i++){
"""+part("     if (i == 0 || i == newnumitems", "     if (!DXAddArrayData")+"""
assert(point[0]==(i==0?3:i==newnumitems-1?100000:50001.5));}""", "#define Error int\n#define OK 1\n"+part("static int Knot","Error\nm_BSpline"))
