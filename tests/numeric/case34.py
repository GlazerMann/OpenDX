"""[EXAMPLES] Accumulate AverageCell neighborhoods in double."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "dxsamples/program_guide/averagecell_parallel.c").read_text()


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


fragment = 'for (i=0; i< numitems; i++) {\n      dataaverage = data_ptr[i];\n      sum = 1;\n      \n      /* there are up to 4 neighbors for every quad */\n      if ((i % (counts[1]-1)) > 0) {\n\tneighbor = i-1;\n\tdataaverage = dataaverage + data_ptr[neighbor];\n\tsum++;\n      }\n      if ((i % (counts[1]-1)) < (counts[1] - 2)) {\n\tneighbor = i+1;\n\tdataaverage = dataaverage + data_ptr[neighbor];\n\tsum++;\n      }\n      neighbor = i-(counts[1]-1);\n      if (neighbor>=0 && neighbor<numitems) {\n\tdataaverage = dataaverage + data_ptr[neighbor];\n\tsum++;\n      }\n      neighbor = i+(counts[1]-1);\n      if (neighbor>=0 && neighbor<numitems) {\n\tdataaverage = dataaverage + data_ptr[neighbor];\n\tsum++;\n      }\n      dataaverage = dataaverage/sum;\n      newdata_ptr[i] = dataaverage;\n    }'
assert fragment in source
probe('\nint main(void){\nint counts[]={2,3},numitems=2,i,sum,neighbor;float data_ptr[]={2e38f,2e38f},newdata_ptr[2];double dataaverage;\n' + fragment + '\nassert(newdata_ptr[0]==data_ptr[0] && newdata_ptr[1]==data_ptr[1]);\n}\n', cpp=False)
assert 'double dataaverage;' in source
