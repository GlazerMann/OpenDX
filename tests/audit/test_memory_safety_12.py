#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/exec/dxmods/_connectvor.c').read_text(encoding='latin-1')
assert 'DXWarning("there must be at least three valid positions to connect");\n    DXFreeInvalidComponentHandle(handle);\n    return OK;' in source, 'DXWarning("there must be at least three valid positions to connect");\n    DXFreeInvalidComponentHandle(handle);\n    return OK;'


import os
import shlex
import subprocess
import tempfile

def compile_run(code, language="c++", extra=(), sources=(), config=False):
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        compiler = os.environ.get("CXX" if language == "c++" else "CC",
                                  "c++" if language == "c++" else "cc")
        flags = shlex.split(os.environ.get("CXXFLAGS" if language == "c++" else "CFLAGS", ""))
        src = tmp / ("probe.cc" if language == "c++" else "probe.c")
        src.write_text(code)
        opts = ["-std=gnu++14" if language == "c++" else "-std=gnu11",
                "-ffunction-sections", "-fdata-sections"]
        if config:
            (tmp / "dxconfig.h").write_text("""
#ifndef DXCONFIG_H
#define DXCONFIG_H
#define linux 1
#define HAVE_IOSTREAM 1
#define HAVE_GETPID 1
#define HAVE_UNLINK 1
#define HAVE_POPEN 1
#define HAVE_PCLOSE 1
#define HAVE_ISATTY 1
#define HAVE_RAND_MAX 1
#define CXX_HAS_TRUE 1
#define CXX_HAS_FALSE 1
#define HAVE_STRRSTR 1
#define HAVE_SYS_TYPES_H 1
#define HAVE_UNISTD_H 1
#define HAVE_STRING_H 1
#define HAVE_ERRNO_H 1
#define HAVE_SYS_PARAM_H 1
#define HAS_S_ISDIR 1
#define HAS_M_PI 1
#define HAS_M_SQRT2 1
#define NEEDS_STRRSTR 1
#endif
""")
            opts += ["-I"+str(tmp), "-I"+str(root / "include"),
                     "-I"+str(root / "src/uipp/base"),
                     "-I"+str(root / "src/uipp/dxuilib"), "-include", "ctype.h"]
        subprocess.run([*shlex.split(compiler), *opts, *flags, *extra, str(src),
                        *map(str, sources), "-Wl,--gc-sections", "-o", str(tmp/"probe")], check=True)
        subprocess.run([str(tmp/"probe")], check=True, timeout=30, cwd=tmp)


start = source.index("  if (validcount < 3)")
end = source.index("\n  }",start)+4
fn = source[start:end]
compile_run(r"""
#include <assert.h>
#define OK 1
static int freed;
static void DXWarning(const char *s) {}
static void DXFreeInvalidComponentHandle(void *h) { assert(h); ++freed; }
static int connect(int validcount) {
    void *handle=&freed;
""" + fn + r"""
    return 0;
}
int main(void) {
    assert(connect(0)==OK && freed==1);
    assert(connect(2)==OK && freed==2);
    assert(connect(3)==0 && freed==2);
}
""",language="c")
