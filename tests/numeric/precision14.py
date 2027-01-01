"""[STREAMLINE] Translate triangle coordinates before interpolation."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/_irregstream.c']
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


probe("double x0=1e6,y0=1e6,x1=x0+1,y1=y0,x2=x0,y2=y0+1,x=x0+.25,y=y0+.25,A,aInv,w[3];"+part("    A = (x1-x0)", "    nA = 0;")+"assert(w[0]==.5 && w[1]==.25 && w[2]==.25);")
