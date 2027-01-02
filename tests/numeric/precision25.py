"""[STREAMLINE] Use the last cell on upper face boundaries."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/_regstream.c']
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


s = part("Reg_FaceWeights(InstanceVars I,")
probe("struct {int cnts[1];} grid={{10}},*ip=&grid;struct {int indices[1];} state,*iI=&state;int i=0;double ipoint[]={9},dels[1];if(0){}"+part("else if (ipoint[i] >=", "\n\t    else\n")+"assert(iI->indices[0]==8 && dels[0]==1);")
