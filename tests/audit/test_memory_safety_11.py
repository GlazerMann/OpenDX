#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/uipp/dxui/MacroParameterNode.C').read_text(encoding='latin-1')
assert 'ListIterator cleanup(*typesList)' in source, 'ListIterator cleanup(*typesList)'
assert 'ListIterator cleanup(*newTypesList)' in source, 'ListIterator cleanup(*newTypesList)'
assert 'delete obsolete;' in source, 'delete obsolete;'
assert 'macroPd->addType(t);' in source, 'macroPd->addType(t);'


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


# Exercise the actual cleanup loop against the actual non-owning List classes.
start=source.index("ListIterator cleanup(*typesList)")
end=source.index("typesList = newTypesList;",start)
fn=source[start:end]
base=root/"src/uipp/base"
compile_run(r"""
#include <cassert>
#include <cstdlib>
#include "List.h"
#include "ListIterator.h"
extern "C" void AssertionFailure(const char*,int) { abort(); }
static int live;
struct DXType { DXType(){++live;} ~DXType(){--live;} };
int main(){
    List *typesList=new List;
    for(int i=0;i<100;i++) typesList->appendElement(new DXType);
""" + fn + r"""
    assert(live==0);
}
""",sources=[base/"List.C",base/"ListIterator.C",base/"Link.C"],config=True)
