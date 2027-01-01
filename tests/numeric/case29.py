"""[HDF5] Keep hyperslab offsets precise until final conversion."""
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


probe('int main(){struct Slab { unsigned start[1],stride[1]; unsigned *getStart(){return start;} unsigned *getStride(){return stride;} } hyperslab={16777217,1};\nint i=0;float datasetOrigin[]={-16777216},datasetDelta[]={1};'+part('const double origin = datasetOrigin', 'static_cast<double>(hyperslab.getStride()[i]);')+'static_cast<double>(hyperslab.getStride()[i]);assert(origin==1 && delta==1);}',cpp=True)
