"""[EQUALIZE] Select the converged inverse CDF bin."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/equalize.c']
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


probe("""
double val=.65,minv=0,maxv=1,ideltab=4,odeltab=.25,deltav=1,bdist,norm,maxnorm=1;
double ibase[]={0,.25,.5,.75}, idpd[]={.25,.25,.25,.25},icpd[]={0,.25,.5,.75};
double odpd[]={.1,.1,.1,.7},ocpd[]={0,.1,.2,.3},obase[]={10,10,10,1/.7};
int bin,lbin,hbin,nbin=4;
IOVAL();
assert(fabs(val-.875)<1e-6);
""", part("#define\tIOVAL()", "#define\tIOLOOP"))
