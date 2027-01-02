"""[CAMERA] Widen pan and rotation calculations."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['dxsamples/supervise/interactors/myinteractors.c', 'src/exec/dxmods/definter.c', 'src/exec/hwrender/hwUserInteractor.c']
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
    if "double vd =" in s:
        probe("float to[]={1e20f,0,0},from[]={0,0,0};"+part("double dx = to" if "double dx = to" in s else "double dx = (double)to", "sqrt(dx*dx + dy*dy + dz*dz);")+"sqrt(dx*dx + dy*dy + dz*dz);assert(isfinite(vd)&&vd>9e19);")
    else:
        assert "double dx, dy, dz;" in s and "double a, v[3]" in s
