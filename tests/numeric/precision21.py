"""[STEREO] Normalize the correct up component in both cameras."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['dxsamples/stereo/src/mycams.c', 'src/exec/hwrender/hwStereoCams.c']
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


for path in paths:
    s = (root/path).read_text()
    probe("double vx,vy,vz,ux,uy,uz,d;float from[]={0,0,1},to[]={0,0,0},up[]={0,2,0};"+part("    vx = (double)from", "    ax = uy")+"assert(vz==1 && uy==1);", "#define ERROR 1\n")
