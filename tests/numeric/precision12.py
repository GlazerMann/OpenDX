"""[HISTOGRAM] Distinguish small ranges from constant data."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/histogram.c']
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


probe("struct {float md_max[1],md_min[1];int md_bins[1];} h={{3e38f},{-3e38f},{4}},*hp=&h;int i=0;double w="+part("((double)hp->md_max[i]", ";")+";assert(isfinite(w)&&w>1e38);")
assert "hp->md_max[i] == hp->md_min[i]" in s
