"""Check normal and extreme ColorBar labels with explicit output capacity."""
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/dxmods/colorbar.c").read_text()
match = re.search(r"^static Error FormatConstantLabel\(.*?^}", source, re.M | re.S)
assert match, "ColorBar label formatter not found"
code = r'''
#include <assert.h>
#include <float.h>
#include <stdio.h>
#include <string.h>
typedef int Error;
#define OK 1
#define ERROR 0
#define ERROR_BAD_PARAMETER 1
static int reported;
static void DXSetError(int code, const char *message)
{
    (void)code;
    (void)message;
    reported++;
}
''' + match[0] + r'''
int main(void)
{
    struct { char text[80]; char guard; } label;
    float values[] = {0.0f, 1.25f, -1.25f, FLT_MAX, -FLT_MAX};
    size_t i;
    for (i = 0; i < sizeof(values) / sizeof(values[0]); ++i) {
        char expected[80];
        int n = snprintf(expected, sizeof(expected), "%f", (double)values[i]);
        label.guard = 'G';
        reported = 0;
        if (n >= 0 && (size_t)n < sizeof(label.text)) {
            assert(FormatConstantLabel(label.text, sizeof(label.text), values[i]));
            assert(strcmp(label.text, expected) == 0);
            assert(reported == 0);
        } else {
            assert(!FormatConstantLabel(label.text, sizeof(label.text), values[i]));
            assert(reported == 1);
        }
        assert(label.guard == 'G');
    }
    {
        struct { char text[5]; char guard; } small = {{0}, 'G'};
        reported = 0;
        assert(!FormatConstantLabel(small.text, sizeof(small.text), 1.25f));
        assert(reported == 1);
        assert(small.guard == 'G');
    }
    return 0;
}
'''
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "colorbar-label"
    subprocess.run([*shlex.split(os.getenv("CC", "cc")),
                    *shlex.split(os.getenv("CFLAGS", "")),
                    "-std=c99", "-x", "c", "-", "-o", str(exe)],
                   input=code, text=True, check=True)
    subprocess.run([str(exe)], check=True)
