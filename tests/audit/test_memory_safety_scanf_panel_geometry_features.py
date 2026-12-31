#!/usr/bin/env python3
"""Exercise ControlPanel's five comment layouts and placement preference.

The production method is compiled unchanged with application/network
doubles; geometry and state transitions are asserted without a GUI.
"""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/uipp/dxuilib/ControlPanel.C").read_text()
start = source.index("boolean ControlPanel::cfgParsePanelComment(")
function = source[start:source.index("\n}", start) + 2]
PROBE = r"""
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstring>
using boolean = bool;
const boolean TRUE = true, FALSE = false;
#define ASSERT assert
struct Display {};
static Display display;
static int warnings=0, errors=0;
static bool placement=true, active=false;
static int DisplayWidth(Display *,int) { return 800; }
static int DisplayHeight(Display *,int) { return 600; }
static void WarningMessage(const char *,...) { ++warnings; }
static void ErrorMessage(const char *,...) { ++errors; }
struct Application {
    Display *getDisplay() { return &display; }
    bool applyWindowPlacements() { return placement; }
};
static Application app;
static Application *theApplication=&app, *theDXApplication=&app;
struct ControlPanel;
struct Network {
    int last=0;
    ControlPanel *found=nullptr;
    ControlPanel *getPanelByInstance(int) { return found; }
    int getLastPanelInstanceNumber() { return last; }
    void setLastPanelInstanceNumber(int n) { last=n; }
};
struct ControlPanel {
    Network storage;
    Network *network=&storage;
    int instanceNumber=-1,xpos=-1,ypos=-1,width=-1,height=-1;
    int geometryCalls=0,sizeCalls=0;
    bool startup=false,developerStyle=false;
    void setGeometry(int,int,int w,int h) { ++geometryCalls; width=w; height=h; }
    void setXYSize(int w,int h) { ++sizeCalls; width=w; height=h; }
    boolean cfgParsePanelComment(const char *,const char *,int);
};
#ifdef HAVE_XINERAMA
struct XineramaScreenInfo { int width,height,x_org,y_org; };
static XineramaScreenInfo monitors[]={{800,600,0,0},{1200,900,800,30}};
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
static void expect(ControlPanel &p, const char *line, int x,int y,int w,int h,bool startup) {
    assert(p.cfgParsePanelComment(line,"example.cfg",1));
    assert(p.xpos==x && p.ypos==y && p.width==w && p.height==h && p.startup==startup);
}
int main() {
    ControlPanel basic;
    expect(basic," panel[0]: position = (0.25,0.5), size = 0.5x0.25, startup = 0",
           200,300,400,150,false);
    assert(basic.instanceNumber==1 && basic.network->last==1);
    assert(basic.geometryCalls==1 && basic.sizeCalls==0);

    ControlPanel style;
    expect(style," panel[2]: position = (0.125,0.25), size = 0.25x0.5, startup = 1, devstyle = 1",
           100,150,200,300,true);
    assert(style.developerStyle && style.instanceNumber==3);

    ControlPanel screen;
    expect(screen," panel[1]: position = (0,0), size = 1x1, startup = 1, devstyle = 0, screen = 0",
           0,0,800,600,true);

    ControlPanel legacy;
    expect(legacy," panel[3]: x = 12, y = 34, width = 56, height = 78, startup = 0",
           12,34,56,78,false);
    assert(legacy.instanceNumber==4);

    ControlPanel oldest;
    placement=false;
    expect(oldest," panel[4]: x = 10, y = 20, width = 30, height = 40",
           10,20,30,40,true);
    assert(oldest.geometryCalls==0 && oldest.sizeCalls==1);

    ControlPanel malformed;
    assert(!malformed.cfgParsePanelComment(" other","example.cfg",1));
    assert(!malformed.cfgParsePanelComment(" panel[0]: x = 12","example.cfg",1));
    assert(malformed.instanceNumber==-1 && malformed.geometryCalls==0 && errors==1);

    placement=true;
    ControlPanel known;
    known.storage.found=&known;
    known.instanceNumber=2;
    expect(known," panel[1]: x = 1, y = 2, width = 3, height = 4",1,2,3,4,true);
    assert(known.instanceNumber==2 && warnings==0);

    ControlPanel absent;
    absent.storage.last=5;
    expect(absent," panel[1]: x = 1, y = 2, width = 3, height = 4",1,2,3,4,true);
    assert(absent.storage.last==5 && warnings==1);

#ifdef HAVE_XINERAMA
    active=true;
    ControlPanel largest;
    expect(largest," panel[0]: position = (0.25,0.5), size = 0.5x0.25, startup = 0",
           1100,480,600,225,false);
    ControlPanel first;
    expect(first," panel[1]: position = (0.25,0.5), size = 0.5x0.25, startup = 1, devstyle = 0, screen = 0",
           200,300,400,150,true);
    ControlPanel second;
    expect(second," panel[2]: position = (0.25,0.5), size = 0.5x0.25, startup = 1, devstyle = 0, screen = 1",
           1100,480,600,225,true);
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
