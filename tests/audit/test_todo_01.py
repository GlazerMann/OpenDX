#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/uipp/base/DXTensor.C').read_text(encoding='latin-1')
assert 'tensors.push_back(subv)' in source, 'tensors.push_back(subv)'
assert 'dim_sizes.resize(ndim)' in source, 'dim_sizes.resize(ndim)'
assert 'formatTensor(strval)' in source, 'formatTensor(strval)'
assert 'component <= 0' in source, 'component <= 0'
assert 'scalars.swap(parsed.scalars)' in source, 'scalars.swap(parsed.scalars)'
source = (root / 'src/uipp/base/DXTensor.h').read_text(encoding='latin-1')
assert 'std::vector<int> dim_sizes' in source, 'std::vector<int> dim_sizes'
assert 'std::string strval' in source, 'std::string strval'
source = (root / 'src/uipp/base/lex.C').read_text(encoding='latin-1')
assert 'static const char *ReservedScriptingWords[]' in source, 'const reserved scripting words'
assert 'const char *w, **p = ReservedScriptingWords' in source, 'const reserved-word cursor'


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


base = root / "src/uipp/base"
value = (base / "DXValue.C").read_text(encoding="latin-1")
fmt = value[value.index("static void clip_trailing_zeros"):value.index("//\n// Returns TRUE if a NULL string")]
fmt += value[value.index("char *DXValue::FormatDouble("):value.index("boolean DXValue::setVector(")]
compile_run(r"""
#include <cassert>
#include <cstdlib>
#include "DXValue.h"
extern "C" void AssertionFailure(const char*, int) { abort(); }
const char *strrstr(const char *s, const char *needle) {
    const char *last = NULL, *p = s;
    while ((p = strstr(p, needle))) { last = p; ++p; }
    return last;
}
""" + fmt + r"""
int main() {
    DXTensor t;
    std::string input = "[";
    for (int i=0; i<200; ++i) input += " 123456.25";
    input += " ]";
    assert(t.setValue(input.c_str()));
    assert(t.getVectorComponentCount() == 200);
    assert(strlen(t.getValueString()) > 128);
    assert(t.setVectorComponentValue(200, 7.25));
    assert(!t.setVectorComponentValue(0, 3));
    assert(!t.setVectorComponentValue(201, 3));
    std::string saved(t.getValueString());
    int index=0;
    assert(!t.setValue("[[1 2] [3]]",index));
    assert(index==0 && saved == t.getValueString());
    assert(!t.setValue("[1, [2]]"));
    assert(saved == t.getValueString());
    DXTensor *copy = t.dup();
    assert(saved == copy->getValueString());
    delete copy;
    assert(t.setValue("[[1 2] [3 4]]"));
    assert(t.getDimensions()==2 && t.getDimensionSize(2)==2);
    assert(!t.setVectorComponentValue(1, 5));
    assert(t.setValue("[9]") && t.getVectorComponentCount()==1);
}
""", sources=[base/"DXTensor.C", base/"lex.C"], config=True)
