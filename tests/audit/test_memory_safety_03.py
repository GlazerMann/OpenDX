#!/usr/bin/env python3
# Source-level regression guards; do not require an X display or a full build.
from pathlib import Path
root = Path(__file__).resolve().parents[2]
source = (root / 'src/uipp/dxl/value.c').read_text(encoding='latin-1')
assert 'MALLOC(len + 1)' in source, 'MALLOC(len + 1)'
assert 'MALLOC(strlen(msg) + 1)' in source, 'MALLOC(strlen(msg) + 1)'
assert 'DeleteDictionary(conn->valueHandlerDict)' in source, 'DeleteDictionary(conn->valueHandlerDict)'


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


handler = source[source.index("static char *link_value_token"):source.index("static DXLError InitializeValueHandler")]
compile_run(r"""
#include <assert.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#define MALLOC malloc
#define FREE free
typedef struct { void *valueHandlerDict; } DXLConnection;
typedef void (*DXLValueHandler)(DXLConnection *, const char *, const char *, void *);
typedef struct { DXLValueHandler handler; const void *data; } HandlerData;
static const char *expected_name;
static const char *expected_value;
static int called;
static void callback(DXLConnection *c, const char *n, const char *v, void *d) {
    assert(!strcmp(n,expected_name) && !strcmp(v,expected_value)); ++called;
}
static HandlerData h = {callback, NULL};
static void *DictFind(void *dict, const char *name) {
    return strcmp(name,expected_name) ? NULL : &h;
}
""" + handler + r"""
int main(void) {
    DXLConnection c = {&h};
    char *name = malloc(3001), *value = malloc(20001), *message = malloc(24000);
    memset(name, 'n', 3000); name[3000]=0;
    memset(value, 'v', 20000); value[20000]=0;
    expected_name=name; expected_value=value;
    strcpy(message,"LINK:  DXLOutput VALUE ");
    strcat(message,name); strcat(message," "); strcat(message,value);
    SystemValueHandler(&c,message,NULL);
    assert(called==1);
    SystemValueHandler(&c,"LINK:  DXLOutput VALUE",NULL);
    SystemValueHandler(&c,"bad",NULL);
    assert(called==1);
    expected_name="empty"; expected_value="";
    SystemValueHandler(&c,"LINK:  DXLOutput VALUE empty",NULL);
    assert(called==2);
    free(name); free(value); free(message);
}
""", language="c")
