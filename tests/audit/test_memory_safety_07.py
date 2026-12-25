#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/uipp/dxuilib/DXPacketIF.C').read_text(encoding='latin-1')
assert 'vsnprintf(NULL, 0, fmt, ap)' in source, 'vsnprintf(NULL, 0, fmt, ap)'
assert 'std::vector<char> buffer' in source, 'std::vector<char> buffer'
assert 'written != size' in source, 'written != size'
assert 'delete[] tempbuf;' in source, 'delete[] tempbuf;'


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


fn = source[source.index("int DXPacketIF::sendFormat"):source.index("int DXPacketIF::sendMacroStart")]
compile_run(r"""
#include <cassert>
#include <cstdio>
#include <cstdarg>
#include <string>
#include <vector>
struct DXPacketIF {
    std::string data;
    int send(int type,const char *s) { data=s; return type; }
    int sendFormat(int type,const char *fmt,...);
};
""" + fn + r"""
int main() {
    DXPacketIF p;
    std::string text(10000,'x');
    assert(p.sendFormat(7,"%s:%d",text.c_str(),123)==7);
    assert(p.data==text+":123");
    assert(p.sendFormat(9,"%s","")==9 && p.data.empty());
}
""")
