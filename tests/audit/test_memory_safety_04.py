#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/uipp/dxuilib/Network.C').read_text(encoding='latin-1')
assert 'std::string interactor_name' in source, 'std::string interactor_name'
assert 'strtol(bracket + 1' in source, 'strtol(bracket + 1'
assert 'parsed > INT_MAX' in source, 'parsed > INT_MAX'
assert 'end[1] !=' in source, 'end[1] !='
assert 'name.assign(start, bracket - start)' in source, 'name.assign(start, bracket - start)'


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


fn = source[source.index("static bool parseInteractorHeader"):source.index("void Network::cfgParseInteractorComment")]
compile_run(r"""
#include <cassert>
#include <string>
#include <cstring>
#include <cstdlib>
#include <cerrno>
#include <climits>
#include <cctype>
""" + fn + r"""
int main() {
    std::string name, long_name(4096,'a');
    int instance;
    assert(parseInteractorHeader(" interactor Scalar[12]: data",name,instance));
    assert(name=="Scalar" && instance==12);
    assert(parseInteractorHeader(("interactor "+long_name+"[1]:").c_str(),name,instance));
    assert(name==long_name && instance==1);
    assert(!parseInteractorHeader("interactor X[1]",name,instance));
    assert(!parseInteractorHeader("interactor X[99999999999999]:",name,instance));
    assert(!parseInteractorHeader("interactor X[0]:",name,instance));
    assert(!parseInteractorHeader("interactor [1]:",name,instance));
    assert(!parseInteractorHeader("interactor X[1",name,instance));
}
""")
