"""[PYTHON] Keep camera vectors precise in the DXLink example."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "py-opendx/test/11-supervise_net.py").read_text()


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


import ast
tree = ast.parse(source)
func = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name=='vector3_to_dx')
scope = {}
exec(compile(ast.Module(body=[func], type_ignores=[]), 'example', 'exec'), scope)
values = [1.,1.000001,1e-12]
assert list(map(float, scope['vector3_to_dx'](values).strip('[] ').split())) == values
