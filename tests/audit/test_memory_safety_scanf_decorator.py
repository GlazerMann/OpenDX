#!/usr/bin/env python3
"""Focused scanf regression checks, runnable without a full OpenDX build."""
from pathlib import Path
import os
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/uipp/dxuilib/Decorator.C").read_text()

assert 'sscanf (cp, "%d", &highlights) == 1' in source
assert source.count(r"decorator %127[^\t]") == 3

start = source.index("boolean Decorator::parseComment (")
function = source[start:source.index("\n}", start) + 2]

probe = r"""
#include <cassert>
#include <cstdio>
#include <cstring>
using boolean=bool;
const bool TRUE = true, FALSE = false;
struct UIComponent {
    static constexpr int UnspecifiedPosition = -1, UnspecifiedDimension = -1;
};
struct Style {
    const char *getKeyString() { return "label"; }
};
static void WarningMessage(const char *, ...) {}
struct Decorator {
    Style *style;
    int x=-1,y=-1,width=-1,height=-1;
    boolean parseComment(const char *,const char *,int);
};
""" + function + r"""
int main() {
    Style style;
    Decorator deco;
    deco.style = &style;
    const char *texts[] = {
         " decorator label\tpos=(1,2) size=3x4 style(default)",
         " decorator label\tpos=(1,2) size=3x4",
         " decorator label\tstyle(default) pos=(1,2) size=3x4"};
    for (const char *text : texts) {
        assert(deco.parseComment(text, "example.cfg", 1));
        assert(deco.x == 1 && deco.y == 2 && deco.width == 3 && deco.height == 4);
    }
    assert(deco.parseComment(" decorator label\tpos=(1,2)", "example.cfg", 2));
    assert(deco.x == -1 && deco.width == -1);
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
