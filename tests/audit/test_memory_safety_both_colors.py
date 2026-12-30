#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Focused headless regression probe; uses the production C source."""
import os
import shlex
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIBDX = ROOT / "src/exec/libdx"

def run_probe(code, sources=()):
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        (tmp / "dxconfig.h").write_text("""#ifndef TEST_DXCONFIG_H
#define TEST_DXCONFIG_H
#define linux 1
#define DX_HEADLESS 1
#define HAVE_SYS_TYPES_H 1
#define HAVE_STRING_H 1
#define HAVE_UNISTD_H 1
#define HAVE_SYS_PARAM_H 1
#define HAVE_RAND_MAX 1
#define HAS_M_PI 1
#define HAS_M_SQRT2 1
#define HAS_S_ISDIR 1
typedef unsigned char ubyte;
#endif
""")
        (tmp / "probe.c").write_text(code)
        compiler = shlex.split(os.environ.get("CC", "cc"))
        flags = shlex.split(os.environ.get("CFLAGS", "-O1 -g"))
        subprocess.run([*compiler, "-std=gnu11", "-ffunction-sections",
                        "-fdata-sections", *flags, "-I" + str(tmp),
                        "-I" + str(ROOT / "include"), "-I" + str(LIBDX),
                        str(tmp / "probe.c"), *map(str, sources),
                        "-Wl,--gc-sections", "-lm", "-o", str(tmp / "probe")],
                       check=True, timeout=90)
        subprocess.run([str(tmp / "probe")], check=True, timeout=30)

run_probe(r"""
#include <assert.h>
#include <string.h>
#include <dx/dx.h>
#include "render.h"
#include "internals.h"

static struct {
    Type type;
    int count, constant, fail_data;
    Pointer data;
} fixture;
static int global_reads, local_reads, errors;
static char positions, connections, polylines;
char *_dxd_both_colors = "both colors", *_dxd_colors = "colors";
char *_dxd_front_colors = "front colors", *_dxd_back_colors = "back colors";
char *_dxd_dep = "dep";
Object _dxd_o_positions = (Object)&positions;
Object _dxd_o_connections = (Object)&connections;
Object _dxd_o_polylines = (Object)&polylines;

Object DXGetComponentValue(Field f, char *name)
{
    (void)f;
    return !strcmp(name, BOTH_COLORS) ? (Object)&fixture : NULL;
}
Array DXGetArrayInfo(Array a, int *count, Type *type, Category *cat,
                     int *rank, int *shape)
{
    assert(a == (Array)&fixture);
    if (count) *count = fixture.count;
    if (type) *type = fixture.type;
    if (cat) *cat = CATEGORY_REAL;
    if (rank) *rank = 1;
    if (shape) *shape = 3;
    return a;
}
int DXGetItemSize(Array a)
{
    assert(a == (Array)&fixture);
    return fixture.type == TYPE_UBYTE ? 3 : 3 * sizeof(float);
}
Array DXQueryConstantArray(Array a, int *n, Pointer p)
{
    if (!fixture.constant) return NULL;
    if (n) *n = fixture.count;
    memcpy(p, fixture.data, DXGetItemSize(a));
    return a;
}
Pointer DXGetArrayData(Array a)
{
    assert(a == (Array)&fixture);
    ++global_reads;
    return fixture.fail_data ? NULL : fixture.data;
}
Pointer DXGetArrayDataLocal(Array a)
{
    assert(a == (Array)&fixture);
    ++local_reads;
    return fixture.fail_data ? NULL : fixture.data;
}
Object DXGetAttribute(Object o, char *name)
{
    assert(o == (Object)&fixture && !strcmp(name, DEP));
    return O_POSITIONS;
}
char *DXGetString(String s) { (void)s; assert(0); return NULL; }
Array DXTypeCheck(Array a, Type t, Category c, int rank, ...)
{ (void)a; (void)t; (void)c; (void)rank; assert(0); return NULL; }
Error DXSetError(ErrorCode e, char *message, ...)
{ (void)e; (void)message; ++errors; return ERROR; }

static void check(Type type, Pointer data, int stride, enum xd mode)
{
    struct xfield xf = {0};
    fixture.type = type; fixture.count = 6; fixture.data = data;
    fixture.constant = 0; fixture.fail_data = 0;
    global_reads = local_reads = 0;
    assert(_dxf_XColors(NULL, &xf, XR_REQUIRED, mode) == OK);
    assert(xf.ncolors == 3 && xf.colors_dep == dep_positions);
    assert(xf.fcst == 0 && xf.bcst == 0);
    assert(xf.fbyte == (type == TYPE_UBYTE) && xf.bbyte == xf.fbyte);
    assert(xf.fcolors == data);
    assert(xf.bcolors == (unsigned char *)data + 3*stride);
    assert(!memcmp(xf.bcolors, (unsigned char *)data + 3*stride, stride));
    assert(local_reads == (mode == XD_LOCAL));
    assert(global_reads == (mode == XD_GLOBAL));
    assert(xf.fcolors_local == (mode == XD_LOCAL));
    assert(!xf.bcolors_local);

    memset(&xf, 0, sizeof(xf));
    fixture.constant = 1;
    assert(_dxf_XColors(NULL, &xf, XR_REQUIRED, mode) == OK);
    assert(xf.fcst && xf.bcst && xf.fcolors == xf.bcolors);
    assert(!memcmp(xf.fcolors, data, stride));

    memset(&xf, 0, sizeof(xf));
    fixture.constant = 0; fixture.fail_data = 1;
    assert(_dxf_XColors(NULL, &xf, XR_REQUIRED, mode) == ERROR);
    fixture.fail_data = 0; fixture.count = 5;
    errors = 0;
    assert(_dxf_XColors(NULL, &xf, XR_REQUIRED, mode) == ERROR);
    assert(errors == 1);
}

int main(void)
{
    RGBByteColor bytes[] = {{1,2,3},{4,5,6},{7,8,9},
                            {10,11,12},{13,14,15},{16,17,18}};
    RGBColor floats[] = {{1,2,3},{4,5,6},{7,8,9},
                         {10,11,12},{13,14,15},{16,17,18}};
    check(TYPE_UBYTE, bytes, sizeof(bytes[0]), XD_GLOBAL);
    check(TYPE_UBYTE, bytes, sizeof(bytes[0]), XD_LOCAL);
    check(TYPE_FLOAT, floats, sizeof(floats[0]), XD_GLOBAL);
    check(TYPE_FLOAT, floats, sizeof(floats[0]), XD_LOCAL);
    return 0;
}
""", [LIBDX / "xfield.c"])
