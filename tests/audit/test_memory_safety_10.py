#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/exec/libdx/series.c').read_text(encoding='latin-1')
assert 'if (!new->group.shape)' in source, 'if (!new->group.shape)'
assert 'if (!DXSetSeriesMember' in source, 'if (!DXSetSeriesMember'
assert 'if (!_CopySeries(new, old, copy))' in source, 'if (!_CopySeries(new, old, copy))'
source = (root / 'src/exec/libdx/group.c').read_text(encoding='latin-1')
assert 'if (copy != COPY_HEADER) DXDelete(val);' in source, 'if (copy != COPY_HEADER) DXDelete(val);'
assert 'g->alloc = g->alloc*2+1;' in source, 'g->alloc = g->alloc*2+1;'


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


series = (root/"src/exec/libdx/series.c").read_text(encoding="latin-1")
fn = series[series.index("static Series\n_CopySeries"):series.index("\n\n",series.index("    return (Object)new;",series.index("Object\n_dxfSeries_Copy")))]
compile_run(r"""
#include <assert.h>
#include <stdlib.h>
typedef struct obj { int n; } *Object;
struct group { int typed,type,category,rank,*shape; };
typedef struct series { struct group group; Object members[4]; int n; } *Series;
enum _dxd_copy { COPY_DATA, COPY_ATTRIBUTES, COPY_HEADER };
static int live_series,live_values,fail_alloc,fail_insert=-1;
static Series DXNewSeries(void) { ++live_series; return calloc(1,sizeof(struct series)); }
static void *DXAllocate(size_t n) { return fail_alloc ? NULL : malloc(n); }
static Object _dxf_CopyObject(Object n,Object o,enum _dxd_copy c) { return n; }
static Object DXGetSeriesMember(Series s,int i,float *pos) {
    *pos=(float)i; return i<s->n?s->members[i]:NULL;
}
static Object DXCopy(Object o,enum _dxd_copy c) { ++live_values; return calloc(1,sizeof(*o)); }
static Series DXSetSeriesMember(Series s,int i,double p,Object v) {
    if(i==fail_insert) return NULL;
    s->members[s->n++]=v; return s;
}
static void DXDelete(Object o) {
    if (!o) return;
    // Distinguish mock series from a copied member by pointer identity/registry.
    extern Series active;
    if ((void*)o==(void*)active) {
        for(int i=0;i<active->n;i++) { free(active->members[i]); --live_values; }
        free(active->group.shape); free(active); active=NULL; --live_series;
    } else { free(o); --live_values; }
}
Series active;
static Series newTracked(void) { active=DXNewSeries(); return active; }
#define DXNewSeries newTracked
""" + fn + r"""
int main(void) {
    struct obj v={0}; int shape=3;
    struct series old={0}; old.group.shape=&shape; old.group.rank=1;
    old.members[0]=old.members[1]=&v; old.n=2;
    fail_alloc=1;
    assert(!_dxfSeries_Copy(&old,COPY_DATA));
    assert(!live_series && !live_values);
    fail_alloc=0; fail_insert=1;
    assert(!_dxfSeries_Copy(&old,COPY_DATA));
    assert(!live_series && !live_values);
    fail_insert=-1;
    Object result=_dxfSeries_Copy(&old,COPY_DATA);
    assert(result && live_series==1 && live_values==2);
    DXDelete(result);
    assert(!live_series && !live_values);
}
""",language="c")
