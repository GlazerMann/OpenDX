#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/exec/dxmods/readimage.c').read_text(encoding='latin-1')
assert 'INT_MAX / bytes_per_pixel / height' in source, 'INT_MAX / bytes_per_pixel / height'
assert 'LONG_MAX / frame_size_bytes' in source, 'LONG_MAX / frame_size_bytes'
assert 'fh[i] = fd; /* owned even if seek fails */' in source, 'fh[i] = fd; /* owned even if seek fails */'
assert 'image_sizes.endframe - frame < delta' in source, 'image_sizes.endframe - frame < delta'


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


fn = source[source.index("static int rawFrameSize"):source.index("int\nm_ReadImage")]
compile_run(r"""
#include <assert.h>
#include <limits.h>
#include <sys/types.h>
""" + fn + r"""
int main(void) {
    long size;
    off_t offset;
    assert(rawFrameSize(640,480,3,&size) && size==921600);
    assert(rawFrameOffset(10000,size,&offset) == ((off_t)9216000000LL==9216000000LL));
    assert(rawFrameSize(INT_MAX,1,1,&size) && size==INT_MAX);
    assert(!rawFrameSize(INT_MAX,2,1,&size));
    assert(!rawFrameSize(INT_MAX,INT_MAX,4,&size));
    assert(!rawFrameSize(0,1,1,&size));
    assert(!rawFrameOffset(-1,100,&offset));
    assert(!rawFrameOffset(2,LONG_MAX,&offset));
}
""",language="c")
