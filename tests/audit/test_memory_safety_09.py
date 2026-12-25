#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/exec/libdx/field.c').read_text(encoding='latin-1')
assert 'if (!_CopyField(new, old, copy))' in source, 'if (!_CopyField(new, old, copy))'
assert 'new->ncomponents = 0;' in source, 'new->ncomponents = 0;'
assert '++new->ncomponents;' in source, '++new->ncomponents;'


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


fn = source[source.index("Object\n_dxfField_Copy"):source.index("\n    return new;\n}",source.index("static Field\n_CopyField(Field new"))+len("\n    return new;\n}")]
compile_run(r"""
#include <assert.h>
#include <stdlib.h>
#define NCOMPONENTS 2
typedef struct object { int count; } *Object;
struct component { const char *name; Object value; };
typedef struct field { int count, ncomponents, comp_alloc; struct component *components, local[2]; } *Field;
enum _dxd_copy { COPY_DATA, COPY_ATTRIBUTES, COPY_HEADER };
static int live_fields, live_values, remaining=99;
static Field DXNewField(void) {
    Field f=calloc(1,sizeof(*f)); f->components=f->local; ++live_fields; return f;
}
static void *DXAllocate(size_t n) { return malloc(n); }
static Object DXReference(Object o) { return o; }
static Object _dxf_CopyObject(Object n,Object o,enum _dxd_copy c) { return n; }
static Object DXCopy(Object o,enum _dxd_copy c) {
    if (!remaining--) return NULL;
    ++live_values; return calloc(1,sizeof(*o));
}
static void DXDelete(Object o) {
    Field f=(Field)o; if (!f) return;
    for(int i=0;i<f->ncomponents;i++) { assert(f->components[i].value); free(f->components[i].value); --live_values; }
    if(f->components!=f->local) free(f->components);
    free(f); --live_fields;
}
static Field _CopyField(Field,Field,enum _dxd_copy);
""" + fn + r"""
int main(void) {
    struct object v={0};
    struct component cs[4]={{"a",&v},{"b",&v},{"c",&v},{"d",&v}};
    struct field old={0}; old.ncomponents=4; old.components=cs;
    remaining=2;
    assert(!_dxfField_Copy(&old,COPY_DATA));
    assert(!live_fields && !live_values);
    remaining=0;
    assert(!_dxfField_Copy(&old,COPY_DATA));
    assert(!live_fields && !live_values);
    remaining=4;
    Object f=_dxfField_Copy(&old,COPY_DATA); assert(f && live_values==4);
    DXDelete(f); assert(!live_fields && !live_values);
}
""",language="c")
