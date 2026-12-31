#!/usr/bin/env python3
"""Focused scanf regression checks, runnable without a full OpenDX build."""
from pathlib import Path
import os
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/uipp/dxui/Node.C").read_text()

assert "if (ionum < 1 || ionum > allowed_params)" in source

start = source.index("boolean Node::parseIOComment(")
end = source.index("\nboolean Node::netParseNodeComment(", start)
function = source[start:end]

probe = r"""
#include <cassert>
#include <cstdio>
#include <cstring>
using boolean = bool;
using Type = int;
#define ASSERT assert
#define STRLEN std::strlen
#define NUL(T) ((T)0)
const bool TRUE = true, FALSE = false;
static bool EqualSubstring(const char *a, const char *b, int n) {
    return std::strncmp(a,b,n) == 0;
}
static int errors = 0;
static void ErrorMessage(const char *, ...) { ++errors; }
struct DXType {
    enum { UndefinedType = 0, ObjectType = 1 };
    static Type ConvertVersionType(Type t) { return t; }
};
struct Network {
    int getNetMajorVersion() { return 3; }
};
struct Node {
    int calls = 0, last_type = -1, last_index = -1;
    bool last_visible = true;
    Network network;
    Network *getNetwork() { return &network; }
    int getInputCount() { return 4; }
    int getOutputCount() { return 4; }
    int setInputSetValue(int i, const char *, Type t, bool) {
        last_index=i; last_type=t; ++calls; return DXType::ObjectType;
    }
    int setInputValue(int i, const char *v, Type t, bool b) {
        return setInputSetValue(i,v,t,b);
    }
    int setOutputValue(int i, const char *v, Type t, bool b) {
        return setInputSetValue(i,v,t,b);
    }
    void setInputVisibility(int i, bool v) { last_index=i; last_visible=v; }
    void setOutputVisibility(int i, bool v) { last_index=i; last_visible=v; }
    void useAssignedOutputValue(int, bool) {}
    boolean parseIOComment(boolean, const char *, const char *, int, boolean);
};
""" + function + r"""
static void expect(Node &node, bool input, const char *comment, int type, bool visible) {
    int before = node.calls;
    assert(node.parseIOComment(input, comment, "example.net", 1, false));
    assert(node.calls == before + 1);
    assert(node.last_index == 1);
    assert(node.last_type == type);
    assert(node.last_visible == visible);
}
int main() {
    Node node;
    expect(node, true, " input[1]: defaulting = 0, visible = 1, type = 7, value = 2", 7, true);
    expect(node, true, " input[1]: type = 7, value = 2", 7, true);
    expect(node, true, " input[1]: defaulting = 0, type = 8, value = 2", 8, true);
    expect(node, true, " input[1]: visible = 0, value = 2", DXType::UndefinedType, false);
    expect(node, false, " output[1]: visible = 0, type = 7, value = 2", 7, false);
    expect(node, false, " output[1]: type = 8, value = 2", 8, true);
    expect(node, false, " output[1]: visible = 1, value = 2", DXType::UndefinedType, true);
    int before = node.calls;
    assert(node.parseIOComment(true, " input[1]:", "example.net", 1, false));
    assert(node.calls == before && errors == 1);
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
