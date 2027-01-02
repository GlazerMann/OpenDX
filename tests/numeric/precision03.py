"""[GRADIENT] Difference regular samples in double."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/_gradient.c']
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


probe("""
double inArray[]={1e8,1e8+1,1e8+2};
float outArray[3],*vectors;
double dx,dxInv=1;
int i,lx,nx,xKnt=3;
REG_LINES_GRADIENT(double);
for(i=0;i<3;i++) assert(outArray[i]==1);
""", "#define DXGetArrayData(x) (x)\n" + part("#define REG_LINES_GRADIENT", "    switch(type)"))
