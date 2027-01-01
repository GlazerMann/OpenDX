"""[POST] Average components with double accumulators."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
paths = ['src/exec/dxmods/_post.c', 'src/exec/dxmods/_post.h']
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


s = (root / "src/exec/dxmods/_post.h").read_text()
probe("""double accumulator[]={4e38,200000002},nArray[2];uint32_t knts[]={2,2},*kPtr;int vPerI=1;
COPYOUT(double,2);assert(nArray[0]==2e38 && nArray[1]==100000001);return 0;error:return 1;""",
      "#define DXGetArrayData(x) (x)\n"+part("#define COPYOUT", "#define TO_POSITIONS_REGULAR"))
