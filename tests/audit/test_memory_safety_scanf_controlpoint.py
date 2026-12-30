#!/usr/bin/env python3
"""Focused scanf regression checks, runnable without a full OpenDX build."""
from pathlib import Path
import os
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/uipp/widgets/ControlPoint.c").read_text()

assert source.count("if (!ReadColormapPoint(fp, &cp_ptr))") == 2
assert 'fscanf(fp,"%lg",&min) != 1' in source
assert 'fscanf(fp,"%lg",&max) != 1' in source
assert "opacity_items == EOF && feof(fp) && !ferror(fp)" in source
assert "opacity_items != 1 || num_points < 0" in source
assert "read_error:\n  fclose(fp);" in source

start = source.index("static int ReadColormapPoint(")
end = source.index("\nvoid LoadColormapFromFile(", start)
function = source[start:end]

probe = r"""
#include <assert.h>
#include <stdio.h>
typedef struct {
    double level, value;
    int wrap_around, x, y;
} ControlPoint;
""" + function + r"""
static int read_point(const char *input, ControlPoint *point) {
    FILE *fp = tmpfile();
    int result;
    assert(fp != NULL);
    assert(fputs(input, fp) >= 0);
    rewind(fp);
    result = ReadColormapPoint(fp, point);
    assert(fclose(fp) == 0);
    return result;
}
int main(void) {
    ControlPoint point;
    assert(read_point("0.25 0.75 0 5 8", &point));
    assert(point.level == 0.25 && point.value == 0.75);
    assert(point.wrap_around == 0 && point.x == 5 && point.y == 8);
    assert(read_point("  1\n 0.5\n 0 4 3\n", &point));
    assert(!read_point("", &point));
    assert(!read_point("0.25 0.75", &point));
    assert(!read_point("0.25 0.75 0 5", &point));
    return 0;
}
"""

with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    code = tmp / "probe.c"
    code.write_text(probe)
    exe = tmp / "probe"
    compiler = shlex.split(os.environ.get("CC", "cc"))
    flags = shlex.split(os.environ.get("CFLAGS", ""))
    subprocess.run(
        [*compiler, *flags, "-std=c99", str(code), "-o", str(exe)],
        check=True,
    )
    subprocess.run([str(exe)], check=True, timeout=10)
