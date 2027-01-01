"""[PYTHON] Preserve small camera components in the spin example."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['py-opendx/test/10-supervise_spin.py']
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


import ast

formats = [n.value for n in ast.walk(ast.parse(s)) if isinstance(n, ast.Constant)
           and isinstance(n.value, str) and " = [%" in n.value]
assert len(formats) >= 2
for fmt in formats:
    assert float((fmt % (4e-8, 1, 0)).split("[")[1].split(",")[0]) == 4e-8
