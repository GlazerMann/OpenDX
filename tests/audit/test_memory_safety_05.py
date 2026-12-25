#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/uipp/dxuilib/EditorWindow.C').read_text(encoding='latin-1')
assert 'mkdtemp(&scratch[0])' in source, 'mkdtemp(&scratch[0])'
assert 'char *data = new char[size + 1]' in source, 'char *data = new char[size + 1]'
assert 'delete[] net_buffer' in source, 'delete[] net_buffer'
assert 'fclose(f) != 0' in source, 'fclose(f) != 0'
assert 'optional && errno == ENOENT' in source, 'optional && errno == ENOENT'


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


helper = source[source.index("static bool readSelectionFile"):source.index("//\n// caller must free the returned memory with delete[]")]
compile_run(r"""
#include <cstdio>
#include <cerrno>
#include <cassert>
#include <cstring>
#define RD_FLAG "rb"
""" + helper + r"""
int main() {
    char *p=NULL; int n=0;
    assert(readSelectionFile("absent", 10, true, p, n) && !p && !n);
    assert(!readSelectionFile("absent", 10, false, p, n));
    FILE *f=fopen("empty","wb"); assert(f && fclose(f)==0);
    assert(readSelectionFile("empty",10,false,p,n) && p && !n && p[0]==0);
    delete[] p; p=NULL;
    f=fopen("data","wb"); assert(f); fputs("abcdef",f); assert(fclose(f)==0);
    assert(!readSelectionFile("data",5,false,p,n) && !p);
    assert(readSelectionFile("data",6,false,p,n) && n==6 && !strcmp(p,"abcdef"));
    delete[] p;
}
""")
