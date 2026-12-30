#!/usr/bin/env python3
"""Focused scanf regression checks, runnable without a full OpenDX build."""
from pathlib import Path
import os
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/uipp/dxui/SequencerNode.C").read_text()

assert source.count(r"loop = %63[^,], step = %63[^,], pal = %63[^\n]") == 2

start = source.index("boolean SequencerNode::parseCommonComments(")
function = source[start:source.index("\n}", start) + 2]

probe = r"""
#include <cassert>
#include <cstdio>
#include <cstring>
using boolean = bool;
const bool TRUE = true, FALSE = false;
static bool EqualSubstring(const char *a, const char *b, int n) {
    return std::strncmp(a,b,n) == 0;
}
static bool EqualString(const char *a, const char *b) {
    return std::strcmp(a,b) == 0;
}
static void ErrorMessage(const char *, ...) {}
struct UIComponent {
    static constexpr int UnspecifiedPosition = -1;
    static bool ParseGeometryComment(const char *, const char *, int,
                                     int *, int *, int *, int *) { return false; }
};
struct Window {
    void setGeometry(int,int,int,int) {}
};
struct Application {
    bool applyWindowPlacements() { return false; }
};
Application app;
Application *theDXApplication = &app;
struct SequencerNode {
    bool startup=false, loop=false, step=false, palindrome=false;
    int min=0,max=0,inc=0,beg=0,end=0,next=0;
    int xpos=-1,ypos=-1,width=0,height=0;
    Window *seq_window=nullptr;
    void deferVisualNotification() {}
    void undeferVisualNotification() {}
    void setMinimumValue(int v) { min=v; }
    void setMaximumValue(int v) { max=v; }
    void setDeltaValue(int v) { inc=v; }
    void setStartValue(int v) { beg=v; }
    void setStopValue(int v) { end=v; }
    boolean parseCommonComments(const char *,const char *,int);
};
""" + function + r"""
int main() {
    SequencerNode node;
    assert(node.parseCommonComments(" vcr[1]: min = 1", "example.net", 1));
    assert(!node.startup && node.min == 0);
    assert(node.parseCommonComments(
        " vcr[1]: min = 1, max = 10, beg = 2, end = 8, cur = 4, inc = 1, loop = on, step = off, pal = on",
        "example.net", 2));
    assert(node.startup && node.min == 1 && node.max == 10 && node.next == 4);
    assert(node.loop && !node.step && node.palindrome);
    assert(node.parseCommonComments(
        " vcr: min = 3, max = 11, beg = 3, end = 11, cur = 5, inc = 2, loop = off, step = on, pal = off",
        "example.net", 3));
    assert(node.min == 3 && node.max == 11 && node.inc == 2 && node.next == 5);
    assert(!node.loop && node.step && !node.palindrome);
    return 0;
}
"""

with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    code = tmp / "probe.cc"
    code.write_text(probe)
    exe = tmp / "probe"
    compiler = shlex.split(os.environ.get("CXX", "c++"))
    flags = shlex.split(os.environ.get("CXXFLAGS", ""))
    subprocess.run(
        [*compiler, *flags, "-std=c++11", str(code), "-o", str(exe)],
        check=True,
    )
    subprocess.run([str(exe)], check=True, timeout=10)
