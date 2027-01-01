"""[HDF5] Preserve double particle cutoffs."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['dxhdf5/dxhdf5base/DhDXH5PtclField.cpp', 'dxhdf5/dxhdf5base/DhDXH5PtclField.h', 'dxhdf5/modules/ImportHDF5Species.cpp']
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


source = (root/"dxhdf5/dxhdf5base/DhDXH5PtclField.cpp").read_text()
assert "TYPE_DOUBLE, 0, 1" in (root/"dxhdf5/modules/ImportHDF5Species.cpp").read_text()
assert "double value;" in (root/"dxhdf5/dxhdf5base/DhDXH5PtclField.h").read_text()
s = source
probe("double dminValues[]={100000001},particle[]={100000000.5};int index=0;assert("+part("dminValues[index] > particle", ")")+");")
