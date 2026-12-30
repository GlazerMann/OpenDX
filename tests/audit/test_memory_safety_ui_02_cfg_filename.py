#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/dxuilib/SaveCFGDialog.C').read_text()
assert 'if (!netname)' in source
assert 'file.compare' in source
assert 'FilenameToCfgname(file.c_str())' in source
assert 'new char[STRLEN(netname) + 1]' not in source


# Extract the actual production function, compile it against a small adapter,
# and exercise representative cases without requiring Motif.
import os
import shlex
import subprocess
import tempfile

start = source.index('char *SaveCFGDialog::getDefaultFileName()')
end = source.index("\n}", start) + 2
code = '\n#include <cassert>\n#include <cstring>\n#include <string>\nstatic char *copy(const std::string &s) {\n    char *r = new char[s.size()+1]; std::memcpy(r,s.c_str(),s.size()+1); return r;\n}\nstruct Network {\n    const char *name;\n    const char *getFileName() { return name; }\n    static char *FilenameToCfgname(const char *s) { return copy(std::string(s)+".cfg"); }\n};\nstruct SaveCFGDialog { Network *network; char *getDefaultFileName(); };\n' + source[start:end] + '\nint main() {\n    Network network = {"my.net"}; SaveCFGDialog dialog = {&network};\n    char *s = dialog.getDefaultFileName(); assert(std::string(s) == "my.cfg"); delete[] s;\n    network.name = "my.network"; s = dialog.getDefaultFileName();\n    assert(std::string(s) == "my.network.cfg"); delete[] s;\n    network.name = NULL; assert(dialog.getDefaultFileName() == NULL);\n}\n'
with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    cpp = tmp / "probe.cpp"
    exe = tmp / "probe"
    cpp.write_text(code)
    subprocess.run([*shlex.split(os.environ.get("CXX", "c++")), "-std=c++11",
                    *shlex.split(os.environ.get("CXXFLAGS", "")),
                    str(cpp), "-o", str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
