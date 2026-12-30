#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/dxuilib/ProcessGroupManager.C').read_text()
assert 'static std::string AssignmentCommand' in source
assert 'std::string grouplist;' in source
assert 'cmd.c_str()' in source
assert 'new char[grouplistSize + 20 * list->getSize()]' not in source


# Extract the actual production function, compile it against a small adapter,
# and exercise representative cases without requiring Motif.
import os
import shlex
import subprocess
import tempfile

start = source.index('static std::string AssignmentCommand(')
end = source.index("\n}", start) + 2
code = '\n#include <cassert>\n#include <string>\n' + source[start:end] + '\nint main() {\n    assert(AssignmentCommand("group attach", "a,b", "host", NULL, false)\n           == "Executive(\\"group attach\\",{\\"a,b: host\\"});\\n");\n    assert(AssignmentCommand("group attach", "a", "host", "arg", false)\n           == "Executive(\\"group attach\\",{\\"a: host arg\\"});\\n");\n    assert(AssignmentCommand("group detach", "\\"a\\",\\"b\\"", NULL, NULL, true)\n           == "Executive(\\"group detach\\",{\\"a\\",\\"b\\"});\\n");\n}\n'
with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    cpp = tmp / "probe.cpp"
    exe = tmp / "probe"
    cpp.write_text(code)
    subprocess.run([*shlex.split(os.environ.get("CXX", "c++")), "-std=c++11",
                    *shlex.split(os.environ.get("CXXFLAGS", "")),
                    str(cpp), "-o", str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
