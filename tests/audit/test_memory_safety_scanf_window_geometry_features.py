#!/usr/bin/env python3
"""Exercise UIComponent's real geometry-comment method with a display double.

Both the single-screen code and the optional Xinerama branch are compiled;
no GUI or X server is required. The screen fixtures use valid screen IDs.
"""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/uipp/base/UIComponent.C").read_text()
start = source.index("boolean UIComponent::ParseGeometryComment(")
function = source[start:source.index("\n}", start) + 2]
PROBE = r"""
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstring>
using boolean = bool;
const boolean TRUE = true, FALSE = false;
#define STRLEN std::strlen
struct Display {};
static Display display;
static int warnings = 0;
static bool active = false;
static int DisplayWidth(Display *, int) { return 800; }
static int DisplayHeight(Display *, int) { return 600; }
static void WarningMessage(const char *, ...) { ++warnings; }
static bool EqualSubstring(const char *a, const char *b, size_t n) {
    return std::strncmp(a,b,n) == 0;
}
struct Application {
    Display *getDisplay() { return &display; }
};
static Application app;
static Application *theApplication = &app;
struct UIComponent {
    static constexpr int UnspecifiedPosition = -1000, UnspecifiedDimension = -1001;
    static boolean ParseGeometryComment(const char *,const char *,int,
                                         int *,int *,int *,int *,const char *);
};
#ifdef HAVE_XINERAMA
struct XineramaScreenInfo { int width,height,x_org,y_org; };
static XineramaScreenInfo monitors[] = {{800,600,0,0},{1200,900,800,30}};
static int screenQueries = 0, screenFrees = 0;
static bool XineramaQueryExtension(Display *,int *a,int *b) { *a=100; *b=101; return true; }
static XineramaScreenInfo *XineramaQueryScreens(Display *,int *n) {
    ++screenQueries;
    *n=2;
    auto *result = static_cast<XineramaScreenInfo *>(std::malloc(sizeof(monitors)));
    assert(result);
    std::memcpy(result, monitors, sizeof(monitors));
    return result;
}
static int XFree(void *p) {
    assert(p);
    ++screenFrees;
    std::free(p);
    return 1;
}
static bool XineramaIsActive(Display *) { return active; }
#endif
""" + function + r"""
static void expect(const char *line, const char *tag, int x, int y, int w, int h) {
    int a=-1,b=-1,c=-1,d=-1;
    assert(UIComponent::ParseGeometryComment(line,"example.cfg",1,&a,&b,&c,&d,tag));
    assert(a==x && b==y && c==w && d==h);
}
int main() {
    expect(" window: position = (0.25,0.5), size = 0.5x0.25",
           nullptr,200,300,400,150);
    expect(" window: position = (0,0), size = 1x1, screen = 0",
           nullptr,0,0,800,600);
    expect(" editor: position = (0.125,0.25), size = 0.25x0.5",
           "editor",100,150,200,300);
    expect(" window: position = (0.25,0.5), size = 3x1",
           nullptr,UIComponent::UnspecifiedPosition,UIComponent::UnspecifiedPosition,
           UIComponent::UnspecifiedDimension,UIComponent::UnspecifiedDimension);
    expect(" window: position = (0.25,0.5), size = 1x3",
           nullptr,UIComponent::UnspecifiedPosition,UIComponent::UnspecifiedPosition,
           UIComponent::UnspecifiedDimension,UIComponent::UnspecifiedDimension);
    int a=7,b=11,c=13,d=17;
    assert(!UIComponent::ParseGeometryComment(" other", "example.cfg", 1,&a,&b,&c,&d,nullptr));
    assert(a==7 && b==11 && c==13 && d==17 && warnings==0);
    assert(UIComponent::ParseGeometryComment(" window: position = (0.25,0.5)",
           "example.cfg",1,&a,&b,&c,&d,nullptr));
    assert(a==7 && b==11 && c==13 && d==17 && warnings==1);
#ifdef HAVE_XINERAMA
    active=true;
    expect(" window: position = (0.25,0.5), size = 0.5x0.25",
           nullptr,1100,480,600,225);
    expect(" window: position = (0.25,0.5), size = 0.5x0.25, screen = 0",
           nullptr,200,300,400,150);
    expect(" window: position = (0.25,0.5), size = 0.5x0.25, screen = 1",
           nullptr,1100,480,600,225);
    assert(screenQueries == 3 && screenFrees == screenQueries);
#endif
    return 0;
}
"""

with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    (tmp / "probe.cc").write_text(PROBE)
    compiler = shlex.split(os.environ.get("CXX", "c++"))
    flags = shlex.split(os.environ.get("CXXFLAGS", ""))
    for name, options in (("single", []), ("multi", ["-DHAVE_XINERAMA=1"])):
        exe = tmp / name
        subprocess.run(
            [*compiler, *flags, "-std=c++11", *options, str(tmp / "probe.cc"),
             "-o", str(exe)], check=True,
        )
        subprocess.run([str(exe)], check=True, timeout=10)
