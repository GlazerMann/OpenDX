"""[EQUALIZE] Retain small histogram probabilities."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/equalize.c']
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


probe("double d[]={16777216,1,1,1,1},c[5];assert(ComputeCPD(5,d,c,0));assert(c[1]<c[2] && c[4]<1);",
      "#define Error int\n#define ERROR 0\n#define OK 1\n#define DXSetError(...)\n"+part("static Error\nComputeCPD","#define\tIVAL"))
