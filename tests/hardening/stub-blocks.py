"""Test the DXlite and DXcallm allocator functions without a configured build."""
import os
from pathlib import Path
import subprocess
import tempfile

lib = Path(__file__).resolve().parents[2] / "src/exec/libdx"
s = (lib / "memorystubs.c").read_text()
start = s.rindex("Pointer", 0, s.index("\nDXAllocate(unsigned int n)"))
code = r"""
#include <assert.h>
#include <string.h>
#include <stdlib.h>
typedef void *Pointer;
typedef int Error;
#define OK 1
static int errors, fail;
#define DXSetError(...) (++errors)
#include "alloclimit.h"
static void *allocate(unsigned n) { return fail ? NULL : malloc(n); }
#define sh_malloc allocate
#define malloc allocate
""" + s[start:s.index("void\nDXInitMaxFreedBlock", start)] + r"""
int main(void) {
    Pointer (*allocators[])(unsigned) = {DXAllocate, DXAllocateZero,
        DXAllocateLocal, DXAllocateLocalZero};
    for (int i = 0; i < 4; ++i) {
        unsigned char *p = allocators[i](64);
        assert(p);
        if (i % 2) assert(!p[0] && !p[63]);
        p[0] = 42;
        errors = 0;
        assert(!allocators[i](65) && errors == 1);
        assert(!DXReAllocate(p, 65) && p[0] == 42);
        DXFree(p);
        p = allocators[i](0);
        assert(p);
        DXFree(p);
    }
    assert(!DXReAllocate(NULL, 65));
    assert(!DXAllocateLocalOnly(1) && !DXAllocateLocalOnlyZero(1));
    fail = 1;
    assert(!DXAllocateZero(1) && !DXAllocateLocalZero(1));
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "test"
    subprocess.run([os.getenv("CC", "cc"), "-std=c99", "-I", lib,
                    "-x", "c", "-", "-o", exe], input=code, text=True, check=True)
    subprocess.run([exe], env=dict(os.environ, DX_LOCAL_ALLOC_LIMIT="64"), check=True)
