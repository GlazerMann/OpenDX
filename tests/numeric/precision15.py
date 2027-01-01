"""[LIBDX] Widen regular float coordinate evaluation."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/libdx/array.c', 'src/exec/libdx/regulararray.c']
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


s = (root/"src/exec/libdx/regulararray.c").read_text()
probe("float origin[]={-3e38f},delta[]={1e38f};int i=4,j=0;float x="+part("EXPAND(float, ", ");").split(", ",1)[1]+";assert(isfinite(x)&&x>9e37);")
assert "REGULAR_GETELEMENT(float, (double)offset)" in (root/"src/exec/libdx/array.c").read_text()
