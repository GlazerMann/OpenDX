#!/usr/bin/env python3
"""Focused scanf regression checks, runnable without a full OpenDX build."""
from pathlib import Path
import os
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/uipp/dxuilib/ControlPanel.C").read_text()

assert "if (items_parsed >= 7)" in source
assert r"decorator %127[^\t]" in source

start = source.index("boolean ControlPanel::cfgParseTitleComment(")
function = source[start:source.index("\n}", start) + 2]

probe = r"""
#include <cassert>
#include <cstdio>
#include <cstring>
#include <string>
using boolean=bool;
const bool TRUE = true, FALSE = false;
static void ErrorMessage(const char *, ...) {}
struct ControlPanel {
    std::string title;
    void setWindowTitle(const char *text) { title=text; }
    boolean cfgParseTitleComment(const char *,const char *,int);
};
""" + function + r"""
int main() {
    ControlPanel panel;
    assert(panel.cfgParseTitleComment(" title: value = Plot", "example.cfg", 1));
    assert(panel.title == "Plot");
    assert(panel.cfgParseTitleComment(" title: value = Controls\n", "example.cfg", 2));
    assert(panel.title == "Controls");
    assert(!panel.cfgParseTitleComment(" title: value = ", "example.cfg", 3));
    assert(panel.title == "Controls");
    std::string longest_title(511, 'a');
    assert(panel.cfgParseTitleComment((" title: value = " + longest_title).c_str(),
                                     "example.cfg", 4));
    assert(panel.title == longest_title);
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
