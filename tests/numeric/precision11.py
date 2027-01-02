"""[REFINE] Retain original double grid samples."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/_refinereg.c']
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


assert "double    *buffer" in s and "TYPE_FLOAT: COPYOUT_CONVERSION(float)" in s
probe("double src[]={100000001,100000003},buf[3]={0},*dst=buf;void *dIn=src;int i,olim=2,nValues=1,oskp=2,nBytes=sizeof(double); COPYDATA(double);assert(buf[0]==100000001&&buf[2]==100000003);", "#define Pointer void *\n"+part("#define COPYDATA(type)", "switch(type)"))
