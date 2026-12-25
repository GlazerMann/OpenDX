#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/uipp/dxuilib/FindStack.C').read_text(encoding='latin-1')
assert 'std::string name' in source, 'std::string name'
assert 'name.swap(element->name)' in source, 'name.swap(element->name)'
source = (root / 'src/uipp/dxuilib/FindToolDialog.C').read_text(encoding='latin-1')
assert 'if (!(data->redoStack)->pop' in source, 'if (!(data->redoStack)->pop'
assert 'if (!(data->undoStack)->pop' in source, 'if (!(data->undoStack)->pop'
assert 'if (popped)' in source, 'if (popped)'
source = (root / 'src/uipp/base/List.C').read_text(encoding='latin-1')
assert 'delete[] sd;' in source, 'List::sort array deallocation'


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
ui = root / "src/uipp/dxuilib"
compile_run(r"""
#include <cassert>
#include <cstdlib>
#include "FindStack.h"
#include "List.h"
extern "C" void AssertionFailure(const char*, int) { abort(); }
int compare_ints(const void *left, const void *right) {
    return *static_cast<const int *>(left) - *static_cast<const int *>(right);
}
int main() {
    FindStack stack;
    std::string name(4096, 'x'), label(8192, 'y'), a, b;
    int instance = 0;
    assert(!stack.pop(a, &instance, b));
    stack.push(name.c_str(), 123, label.c_str());
    stack.push("small", 7, "label");
    assert(stack.pop(a,&instance,b) && a=="small" && instance==7);
    assert(stack.pop(a,&instance,b) && a==name && b==label && instance==123);
    assert(!stack.pop(a,&instance,b));
    stack.push(name.c_str(), 1, label.c_str());
    stack.clear();
    assert(stack.getSize()==0);
    List list;
    int values[] = {3, 1, 2};
    for (int &value : values) assert(list.appendElement(&value));
    list.sort(compare_ints);
    assert(list.getElement(1) == &values[1]);
    assert(list.getElement(2) == &values[2]);
    assert(list.getElement(3) == &values[0]);
}
""", sources=[ui/"FindStack.C",base/"Stack.C",base/"List.C",base/"ListIterator.C",base/"Link.C"],config=True)
