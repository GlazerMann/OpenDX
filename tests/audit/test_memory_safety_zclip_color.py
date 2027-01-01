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
#define byte signed char
typedef signed char dx_byte;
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
#include <math.h>
#include <dx/dx.h>
#include "render.h"

int DXIsElementInvalid(InvalidComponentHandle h, int i)
{ (void)h; (void)i; assert(0); return 0; }
void DXDebug(char *classes, char *message, ...) { (void)classes; (void)message; }

static void equal(float actual, float expected)
{ assert(fabsf(actual - expected) < 1e-6f); }
static void check_rgb(RGBColor actual, float r, float g, float b)
{ equal(actual.r, r); equal(actual.g, g); equal(actual.b, b); }

/* Source colors are affine in x/y, so interpolated samples must agree
 * with the same function evaluated at the generated positions. */
static void check(int quads, int flat, int mode, int constant, int two_outside)
{
    struct xfield xf = {0}, xx = {0};
    Point box[8] = {{0}}, pos[] = {{0,0,0},{2,0,-2},{0,2,-2},{2,2,-2}};
    int triangles[] = {0,1,2,0,1,2};
    int quadrilaterals[] = {0,1,2,3,0,1,2,3};
    RGBByteColor fbyte[4], bbyte[4];
    RGBColor ffloat[4], bfloat[4], map[256] = {{0}};
    unsigned char fi[] = {8,21,40,62}, bi[] = {75,89,108,119};
    float opfloat[4], omap[256] = {0};
    unsigned char opbyte[4], oi[] = {4,9,99,203};

    if (two_outside) pos[1].z = 0;
    for (int i = 0; i < 4; ++i) {
        float x = pos[i].x, y = pos[i].y;
        fbyte[i] = (RGBByteColor){32+x*32+y*16, 64+x*16, 128-y*32};
        bbyte[i] = (RGBByteColor){96-y*16, 160-x*32, 32+x*16+y*32};
        ffloat[i] = (RGBColor){fbyte[i].r/256.f, fbyte[i].g/256.f, fbyte[i].b/256.f};
        bfloat[i] = (RGBColor){bbyte[i].r/256.f, bbyte[i].g/256.f, bbyte[i].b/256.f};
        map[fi[i]] = ffloat[i]; map[bi[i]] = bfloat[i];
        opbyte[i] = 32+x*32+y*16;
        omap[oi[i]] = opfloat[i] = opbyte[i]/256.f;
    }
    xf.box = box; xf.nearPlane = -1; xf.positions = pos;
    xf.colors_dep = flat ? dep_connections : dep_positions;
    xf.fcst = xf.bcst = xf.ocst = constant;
    if (mode == 0) {
        xf.fcolors = fbyte; xf.bcolors = bbyte; xf.opacities = opbyte;
        xf.fbyte = xf.bbyte = xf.obyte = 1;
    } else if (mode == 1) {
        xf.fcolors = ffloat; xf.bcolors = bfloat; xf.opacities = opfloat;
    } else if (mode == 2) {
        xf.fcolors = fi; xf.bcolors = bi; xf.opacities = oi;
        xf.cmap = map; xf.omap = omap;
    } else {
        xf.fcolors = fbyte; xf.bcolors = bfloat; xf.opacities = opbyte;
        xf.fbyte = xf.obyte = 1;
    }

    /* Start at element 1 so the connection-dependent path must index a
     * nonzero item.  Clipping creates one or more triangles. */
    int next = quads
        ? _dxf_zclip_quads(&xf, quadrilaterals, 1, NULL, 2, &xx, INV_VALID)
        : _dxf_zclip_triangles(&xf, triangles, 1, NULL, 2, &xx, INV_VALID);
    assert(next == 2 && xx.nconnections > 0);
    assert(!xx.fbyte && !xx.bbyte && !xx.obyte && !xx.cmap && !xx.omap);
    const RGBColor *f = xx.fcolors, *b = xx.bcolors;
    const float *o = xx.opacities;
    for (int i = 0; i < xx.nconnections; ++i) {
        Triangle t = xx.c.triangles[i];
        int points[] = {t.p, t.q, t.r};
        for (int j = 0; j < 3; ++j) {
            Point p = xx.positions[points[j]];
            assert(p.z <= xf.nearPlane);
            int k = flat ? i : points[j];
            Point source = constant ? pos[0] : flat ? pos[1] : p;
            float x = source.x, y = source.y;
            check_rgb(f[k], (32+x*32+y*16)/256.f, (64+x*16)/256.f, (128-y*32)/256.f);
            check_rgb(b[k], (96-y*16)/256.f, (160-x*32)/256.f, (32+x*16+y*32)/256.f);
            equal(o[k], (32+x*32+y*16)/256.f);
        }
    }
}

int main(void)
{
    for (int q = 0; q < 2; ++q)
        for (int f = 0; f < 2; ++f)
            for (int m = 0; m < 4; ++m)
                for (int c = 0; c < 2; ++c)
                    for (int t = 0; t < 2; ++t)
                        check(q, f, m, c, t);
    return 0;
}
""", [LIBDX / "zclipT.c", LIBDX / "zclipQ.c"])
