"""[HDF5] Retain coordinate attributes in double precision."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "dxhdf5/dxhdf5base/DhH5FieldFile.cpp").read_text()


def part(start, end):
    first = source.index(start)
    return source[first:source.index(end, first + len(start))]


def probe(code, cpp=False):
    with tempfile.TemporaryDirectory() as directory:
        exe = Path(directory) / "probe"
        compiler = os.environ.get("CXX", "c++") if cpp else os.environ.get("CC", "cc")
        headers = "#include <math.h>\n#include <float.h>\n#include <assert.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
        subprocess.run([compiler, "-std=c++17" if cpp else "-std=c99", "-x",
                        "c++" if cpp else "c", "-", "-lm", "-o", str(exe)],
                       input=headers + code, text=True, check=True)
        subprocess.run([str(exe)], check=True)


assert 'NATIVE_DOUBLE' in (root/'dxhdf5/dxhdf5base/DhH5General.cpp').read_text()
assert 'vector< double > datasetOrigin' in (root/'dxhdf5/dxhdf5base/DhH5FieldFile.h').read_text()
probe('int main(){double datasetOrigin[]={-16777217.},datasetDelta[]={1};int i=0;'+part('const double origin = datasetOrigin', 'static_cast<double>(hyperslab.getStart()')+'16777216.;assert(origin==-1);}', cpp=True)
