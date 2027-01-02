"""[DIVCURL] Keep regular derivatives in double."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/_divcurl.c']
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


line = part("dx[0] = ", ";")
probe("double a=1e8,b=a+1,*next=&b,*last=&a,dx[3],xStep=1;" + line + ";assert(dx[0]==1);")
