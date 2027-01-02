"""Run the public allocation functions with deterministic arena substitutes."""
import os
from pathlib import Path
import subprocess
import tempfile

lib = Path(__file__).resolve().parents[2] / "src/exec/libdx"
s = (lib / "memory.c").read_text()
start = s.rindex("Pointer", 0, s.index("\nDXAllocate(unsigned int n)"))
end = s.index("/* malloc and free get redefined", start)
code = r"""
#include <assert.h>
#include <stdlib.h>
#include <string.h>
typedef void *Pointer;
typedef int (*Scavenger)(unsigned long);
static int errors, calls, kind;
#define DXSetError(...) (++errors)
#include "alloclimit.h"
struct arena { unsigned max_user; int scavenger_running; };
static struct arena a = {16}, b = {128}, *small = &a, *large = &b;
static int trace;
#define DXinitdx() 1
#define DXTraceAlloc(t) 1
#define DXResetError() ((void)0)
#define DXGetError() 0
#define ERROR_NONE 0
#define FOUND(x) 0
#define DXFoundAlloc() ((void)0)
#define SMALL(x) (kind == 1)
#define LARGE(x) (kind == 2)
#define USIZE(x) 8
#define USER 0
#define afree(a,x) free(x)
static int _dxfscavenge(unsigned long n) { return 0; }
#define _dxflscavenge _dxfscavenge
static void *amalloc(struct arena *a, unsigned n) {
    ++calls;
    return malloc(n ? n : 1);
}
static void *arealloc(struct arena *a, void *x, unsigned n) {
    ++calls;
    return realloc(x, n ? n : 1);
}
#ifdef REDIRECT
#define malloc(n) DXAllocate(n)
#define realloc(x,n) DXReAllocate(x,n)
#endif
""" + s[start:end] + r"""
int main(void) {
    Pointer (*allocators[])(unsigned) = {DXAllocate, DXAllocateZero,
        DXAllocateLocalOnly, DXAllocateLocalOnlyZero, DXAllocateLocal,
        DXAllocateLocalZero};
    for (int i = 0; i < 6; ++i) {
        unsigned char *p = allocators[i](64);
        assert(p);
        if (i % 2) assert(!p[0] && !p[63]);
        free(p);
        calls = errors = 0;
        assert(!allocators[i](65) && errors == 1 && !calls);
    }
    assert(!DXReAllocate(NULL, 65));
    for (kind = 1; kind <= 3; ++kind) {
#ifdef REDIRECT
        if (kind == 3) break;
#endif
        unsigned char *p = DXAllocate(8);
        p[0] = 27;
        calls = errors = 0;
        assert(!DXReAllocate(p, 65) && errors == 1 && !calls && p[0] == 27);
        p = DXReAllocate(p, 64);
        assert(p && p[0] == 27);
        free(p);
    }
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "test"
    for flags in [[], ["-DREDIRECT"]]:
        subprocess.run([os.getenv("CC", "cc"), "-std=c99", "-I", lib, *flags,
                        "-x", "c", "-", "-o", exe], input=code, text=True, check=True)
        subprocess.run([exe], env=dict(os.environ, DX_LOCAL_ALLOC_LIMIT="64"), check=True)
