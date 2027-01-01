"""[LIBDX] Round signed interpolated samples symmetrically."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/libdx/cubesII.c', 'src/exec/libdx/cubesRR.c', 'src/exec/libdx/linesII1D.c', 'src/exec/libdx/linesRI1D.c', 'src/exec/libdx/linesRR1D.c', 'src/exec/libdx/quadsII2D.c', 'src/exec/libdx/quadsRR2D.c', 'src/exec/libdx/tetras.c', 'src/exec/libdx/trisRI2D.c']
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
    s = (root / path).read_text()
    expr = part("*r++ = (type)(round ?", ";").split("=", 1)[1].replace("type", "int").replace("round ?", "1 ?")
    probe("double sample=-3; assert(" + expr + " == -3); sample=-2.5; assert(" + expr + " == -3);")
