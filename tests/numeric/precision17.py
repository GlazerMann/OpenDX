"""[PIE] Normalize raw weights before summation."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/pie.c']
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


probe("""double data[]={1e308,1e308};float percentarray[2];int i,numitems=2,percentflag=2;
FILL_PERCENT_ARRAY(double);assert(percentarray[0]==180 && percentarray[1]==180);
data[0]=data[1]=0;FILL_PERCENT_ARRAY(double);return 1;error:return 0;""",
"#define DXGetArrayData(x) (x)\n#define DXSetError(...)\n"+part("#define FILL_PERCENT_ARRAY","Error m_Pie"))
