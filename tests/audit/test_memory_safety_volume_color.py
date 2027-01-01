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
#include "volume.c"

int main(void)
{
    struct xfield field = {0}, *xf = &field;
    RGBByteColor front[] = {{1,2,3}, {4,5,6}, {7,8,9}};
    RGBColor back[] = {{.1f,.2f,.3f}, {.4f,.5f,.6f}, {.7f,.8f,.9f}};
    unsigned char indices[] = {3, 11, 25}, byte_opacity[] = {1, 2, 3};
    float float_opacity[] = {.1f, .2f, .3f};
    RGBColor map[256] = {{0}};
    float omap[256] = {0};

    xf->fcolors = front; xf->bcolors = back;
    xf->fbyte = 1; xf->bbyte = 0;
    for (int i = 0; i < 3; ++i) {
        assert(FCOLORP(i) == &front[i]);
        assert(BCOLORP(i) == &back[i]);
        assert(((RGBByteColor *)FCOLORP(i))->b == front[i].b);
    }
    xf->fcst = 1;
    assert(FCOLORP(2) == front && BCOLORP(2) == &back[2]);
    xf->fcst = 0; xf->bcst = 1;
    assert(FCOLORP(2) == &front[2] && BCOLORP(2) == back);
    xf->fcolors = back; xf->bcolors = front;
    xf->fbyte = 0; xf->bbyte = 1; xf->bcst = 0;
    assert(FCOLORP(2) == &back[2] && BCOLORP(2) == &front[2]);

    xf->cmap = map; xf->fcolors = indices; xf->bcolors = indices;
    assert(FCOLORP(2) == &indices[2] && BCOLORP(2) == &indices[2]);
    xf->bcst = 1;
    assert(BCOLORP(2) == indices);
    xf->fcolors = xf->bcolors = NULL;
    assert(FCOLORP(2) == NULL && BCOLORP(2) == NULL);
    xf->cmap = NULL;
    assert(FCOLORP(2) == NULL && BCOLORP(2) == NULL);

    xf->opacities = byte_opacity; xf->obyte = 1;
    assert(OPACITYP(2) == &byte_opacity[2]);
    xf->ocst = 1;
    assert(OPACITYP(2) == byte_opacity);
    xf->ocst = xf->obyte = 0; xf->omap = omap;
    assert(OPACITYP(2) == &byte_opacity[2]);
    xf->omap = NULL; xf->opacities = float_opacity;
    assert(OPACITYP(2) == &float_opacity[2]);
    xf->opacities = NULL;
    assert(OPACITYP(2) == NULL);
    return 0;
}
""")
