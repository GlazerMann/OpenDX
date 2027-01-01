"""[DFT] Reduce phase indices before trigonometric evaluation."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/fourier.c']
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


pre = "typedef float xf_type;\ntypedef struct {float r,i;} complex_t;\n"
probe("""complex_t a[1023]={0},b[1023];a[1022].r=1;dft(1023,a,b,0);
assert(hypot(b[1022].r-cos(2*M_PI/1023),b[1022].i+sin(2*M_PI/1023))<1e-7);""",pre+part("static void\ndft (n,"))
