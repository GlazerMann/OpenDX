#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Focused headless regression probe; uses the production C source."""
import os
import re
import shlex
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIBDX = ROOT / "src/exec/libdx"

def run_probe(code):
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
        # Build the actual generated renderer and lighting implementation.
        rules = (LIBDX / "local.mk.in").read_text().replace("@CPP@", "$(CC) -E")
        (tmp / "local.mk").write_text(rules.replace("@DX_TEMPLATE_LINES@", "no"))
        targets = ["triangle.c", "quad.c", "lbshade.c", "lightClass.h"]
        subprocess.run(["make", "-s", "-f", "local.mk", f"srcdir={LIBDX}",
                        "CC=" + os.environ.get("CC", "cc"), *targets],
                       cwd=tmp, check=True, timeout=60)
        # The old generated code aliased the lit float array through the
        # generic source pointer. Guard the separation even though the
        # old control flow could render these particular inputs correctly.
        for name in ("triangle.c", "quad.c"):
            generated = (tmp / name).read_text()
            assert not re.search(r"\b[fb]colors\s*=\s*\(Pointer\)\s*\(?vcolors", generated)
            assert not re.search(r"\(RGBByteColor\s*\*\)\s*colors", generated)
        sources = [tmp / name for name in targets if name.endswith(".c")]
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
#include <math.h>
#include <dx/dx.h>
#include "render.h"

Pointer DXAllocate(unsigned int n) { return malloc(n); }
Error DXFree(Pointer p) { free(p); return OK; }
void DXMessage(char *message, ...) { (void)message; assert(0); }
Error DXSetError(ErrorCode e, char *message, ...)
{ (void)e; (void)message; assert(0); return ERROR; }
int DXIsElementInvalid(InvalidComponentHandle h, int i)
{ (void)h; (void)i; assert(0); return 0; }
int DXIsElementValid(InvalidComponentHandle h, int i)
{ (void)h; (void)i; assert(0); return 0; }
Error _dxf_MergeBackIntoZ(struct buffer *buf)
{ (void)buf; assert(0); return ERROR; }
int _dxf_zclip_triangles(struct xfield *xf, int *e, int i, int *indices,
                        int n, struct xfield *xx, inv_stat status)
{ (void)xf; (void)e; (void)i; (void)indices; (void)n; (void)xx; (void)status; assert(0); return 0; }
int _dxf_zclip_quads(struct xfield *xf, int *e, int i, int *indices,
                    int n, struct xfield *xx, inv_stat status)
{ (void)xf; (void)e; (void)i; (void)indices; (void)n; (void)xx; (void)status; assert(0); return 0; }

#define SIDE 8
static void raster(int quad, int reversed, int lit, int format, int constant,
                   int translucent, struct fast *pixels)
{
    struct buffer buf = {0};
    struct xfield xf = {0};
    struct lightList lights = {0};
    Point pos[] = {{1,1,1},{5,1,1},{1,5,1},{5,5,1}};
    Vector normal = {0,0,1};
    Triangle t = reversed ? (Triangle){0,2,1} : (Triangle){0,1,2};
    Quadrilateral q = reversed ? (Quadrilateral){0,2,1,3} : (Quadrilateral){0,1,2,3};
    RGBByteColor fb[] = {{32,64,96},{64,64,96},{32,96,96},{64,96,96}};
    RGBByteColor bb[] = {{128,32,64},{128,64,64},{160,32,64},{160,64,64}};
    RGBColor ff[4], bf[4], map[256] = {{0}};
    unsigned char fi[] = {0,5,9,17}, bi[] = {33,42,81,127};
    float opacity[] = {.5f,.5f,.5f,.5f};

    for (int i = 0; i < 4; ++i) {
        ff[i] = (RGBColor){fb[i].r/256.f,fb[i].g/256.f,fb[i].b/256.f};
        bf[i] = (RGBColor){bb[i].r/256.f,bb[i].g/256.f,bb[i].b/256.f};
        map[fi[i]] = ff[i]; map[bi[i]] = bf[i];
    }
    /* Lighting's existing constant-map path uses entry zero, so use that
     * same color on both sides in this one representation combination. */
    if (format == 2 && constant)
        map[0] = ff[0], bi[0] = 0;

    xf.positions = pos; xf.normals = &normal; xf.ncst = 1;
    xf.colors_dep = dep_positions; xf.normals_dep = dep_positions;
    xf.fcst = xf.bcst = constant;
    if (format == 0) {
        xf.fcolors = ff; xf.bcolors = bf;
    } else if (format == 1) {
        xf.fcolors = fb; xf.bcolors = bb;
        xf.fbyte = xf.bbyte = 1;
    } else {
        xf.fcolors = fi; xf.bcolors = bi; xf.cmap = map;
    }
    if (translucent) xf.opacities = opacity;
    if (lit) {
        lights.ambient = (RGBColor){.5f,.5f,.5f};
        xf.lights = &lights;
    }

    buf.width = buf.height = SIDE;
    buf.max = (Point){SIDE,SIDE,10}; buf.pix_type = pix_fast;
    buf.u.fast = pixels;
    for (int i = 0; i < SIDE*SIDE; ++i) pixels[i] = (struct fast){{0,0,0},0};
    assert(quad ? _dxf_Quad(&buf,&xf,1,&q,NULL,0,0,INV_VALID)
                : _dxf_Triangle(&buf,&xf,1,&t,NULL,0,0,INV_VALID));
    assert(buf.pixels > 0);
    assert(buf.triangles == (quad ? 2 : 1));
}

static void compare(const struct fast *actual, const struct fast *expected, float scale)
{
    for (int i = 0; i < SIDE*SIDE; ++i) {
        assert(fabsf(actual[i].c.r - expected[i].c.r*scale) < 1e-6f);
        assert(fabsf(actual[i].c.g - expected[i].c.g*scale) < 1e-6f);
        assert(fabsf(actual[i].c.b - expected[i].c.b*scale) < 1e-6f);
        assert(actual[i].z == expected[i].z);
    }
}

int main(void)
{
    struct fast plain[SIDE*SIDE], shaded[SIDE*SIDE], actual[SIDE*SIDE];
    for (int q = 0; q < 2; ++q)
        for (int r = 0; r < 2; ++r)
            for (int c = 0; c < 2; ++c)
                for (int t = 0; t < 2; ++t) {
                    raster(q,r,0,0,c,t,plain);
                    raster(q,r,1,0,c,t,shaded);
                    compare(shaded,plain,.5f);
                    raster(q,r,0,1,c,t,actual);
                    compare(actual,plain,1.f);
                    raster(q,r,1,1,c,t,actual);
                    compare(actual,shaded,1.f);
                    if (!c) {
                        raster(q,r,0,2,c,t,actual);
                        compare(actual,plain,1.f);
                        raster(q,r,1,2,c,t,actual);
                        compare(actual,shaded,1.f);
                    } else {
                        raster(q,r,0,2,c,t,plain);
                        raster(q,r,1,2,c,t,actual);
                        compare(actual,plain,.5f);
                    }
                }
    return 0;
}
""")
