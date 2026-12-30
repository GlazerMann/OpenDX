#!/usr/bin/env python3
"""Focused scanf regression checks, runnable without a full OpenDX build."""
from pathlib import Path
import os
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/uipp/dxuilib/ImageNodeUtils.C").read_text()

assert 'sscanf(v,"%d",&val) != 1' in source
assert 'sscanf(v,"%lf",&val) != 1' in source

names = (
    "boolean ImageNode::isSetAutoAxesFlag(",
    "int ImageNode::getAutoAxesString (",
    "int ImageNode::getAutoAxesInteger(",
    "double ImageNode::getAutoAxesDouble(",
)
function = "\n".join(
    source[source.index(name):source.index("\n}", source.index(name)) + 2]
    for name in names
)

probe = r"""
#include <cassert>
#include <cstdio>
#include <cstring>
using boolean = bool;
const bool TRUE = true, FALSE = false;
static bool EqualString(const char *a, const char *b) {
    return std::strcmp(a, b) == 0;
}
struct ImageNode {
    const char *value;
    const char *getInputValueString(int) { return value; }
    boolean isSetAutoAxesFlag(int);
    int getAutoAxesString(int, char *);
    int getAutoAxesInteger(int);
    double getAutoAxesDouble(int);
};
""" + function + r"""
int main() {
    ImageNode node;
    char buffer[128];
    node.value = "42";
    assert(node.getAutoAxesInteger(0) == 42);
    assert(node.isSetAutoAxesFlag(0));
    node.value = "0";
    assert(!node.isSetAutoAxesFlag(0));
    node.value = "1.25";
    assert(node.getAutoAxesDouble(0) == 1.25);
    node.value = "\"Helvetica\"";
    assert(node.getAutoAxesString(0, buffer) == 9);
    assert(std::strcmp(buffer, "Helvetica") == 0);
    node.value = "\"\"";
    assert(node.getAutoAxesString(0, buffer) == 0 && buffer[0] == 0);
    const char *values[] = {"", "NULL", " ", nullptr};
    for (const char *s : values) {
        node.value = s;
        assert(!node.isSetAutoAxesFlag(0));
        assert(node.getAutoAxesInteger(0) == 0);
        assert(node.getAutoAxesDouble(0) == 0.0);
        assert(node.getAutoAxesString(0, buffer) == 0);
        assert(buffer[0] == 0);
    }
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
