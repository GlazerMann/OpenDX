"""[LIBDX] Normalize tetrahedral weights in double."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/libdx/tetras.c']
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


pre = """typedef struct {float x,y,z;} Point;
typedef struct {float p,q,r,s;} BaryCoord;
typedef struct {Point *point,*p0,*p1,*p2,*p3; BaryCoord *bary; float fuzz;} TetraArgs;
enum {INSIDE,ZERO_VOLUME,POS_OUT,NEG_OUT,POS_FUZZ};
"""
probe("""Point o={0},a={1e-20f,0,0},b={0,1e-20f,0},c={0,0,1e-20f},p={2.5e-21f,2.5e-21f,2.5e-21f}; BaryCoord w;
TetraArgs t={&p,&o,&a,&b,&c,&w,0};assert(_dxfbarycentric_coords(&t)==INSIDE && fabs(w.p-.25)<1e-6);""", pre+part("static int _dxfbarycentric_coords (TetraArgs *args)", "\n}")+"\n}")
