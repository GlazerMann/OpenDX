#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/dxuilib/ConfigurationDialog.C').read_text()
assert 'ReadUITextFile(path.c_str())' in source
assert 'new char[helpsize + 30]' not in source

source = (ROOT / 'src/uipp/base/IBMApplication.C').read_text()
assert 'ReadUITextFile(path.c_str())' in source
assert 'new char[helpsize + 1]' not in source

source = (ROOT / 'src/uipp/startup/StartupWindow.C').read_text()
assert 'ReadUITextFile(path.c_str())' in source
assert 'new char[helpsize + 1]' not in source

import os
import shlex
import subprocess
import tempfile

with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    (tmp / "sample").write_text("help text\nsecond line\n")
    (tmp / "empty").touch()
    (tmp / "probe.cpp").write_text(r"""
#include "UIFileText.h"
#include <cassert>
int main() {
    std::unique_ptr<char[]> s(ReadUITextFile("sample"));
    assert(s && std::string(s.get()) == "help text\nsecond line\n");
    s.reset(ReadUITextFile("empty"));
    assert(s && std::string(s.get()).empty());
    assert(!ReadUITextFile("missing"));
    return 0;
}
""")
    exe = tmp / "probe"
    subprocess.run([*shlex.split(os.environ.get("CXX", "c++")), "-std=c++11",
                    *shlex.split(os.environ.get("CXXFLAGS", "")),
                    "-I", str(ROOT / "src/uipp/base"), str(tmp / "probe.cpp"),
                    "-o", str(exe)], check=True)
    subprocess.run([str(exe)], cwd=tmp, check=True)
