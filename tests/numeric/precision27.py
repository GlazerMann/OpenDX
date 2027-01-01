"""[FFT] Scale inverse butterflies before storing."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/fourier.c']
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


pre = "typedef float xf_type;\ntypedef struct {float r,i;} complex_t;\n"
probe("""complex_t f[4]={{2e38f,0},{2e38f,0},{2e38f,0},{2e38f,0}},tr[8];int br[16];
fft_brev(br,2);fft_trig(tr,2,1);fft(f,2,tr,br,1);assert(f[0].r==2e38f && f[1].r==0);
fft_trig(tr,2,0);fft(f,2,tr,br,0);assert(f[3].r==2e38f);""",pre+part("static void\nfft_trig (t,", "static void\ndft (n,"))
