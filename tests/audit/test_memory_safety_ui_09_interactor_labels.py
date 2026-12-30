#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/dxui/InteractorNode.C').read_text()
assert 'std::unique_ptr<char[]> replacement' in source
assert 'replacement.release()' in source
assert 'this->lastInteractorLabel = new char[STRLEN(label)+1]' not in source


# Extract the actual production function, compile it against a small adapter,
# and exercise representative cases without requiring Motif.
import os
import shlex
import subprocess
import tempfile

start = source.index('void InteractorNode::saveInteractorLabel(')
end = source.index("\n}", start) + 2
code = '\n#include <cassert>\n#include <cstring>\n#include <memory>\n#include <string>\ntypedef bool boolean;\nstatic char *DuplicateString(const char *s) {\n    char *r = new char[std::strlen(s)+1]; std::strcpy(r,s); return r;\n}\nstruct InteractorNode {\n    char *lastInteractorLabel = NULL;\n    ~InteractorNode() { delete[] lastInteractorLabel; }\n    void saveInteractorLabel(const char *, boolean);\n};\n' + source[start:end] + '\nint main() {\n    InteractorNode node;\n    node.saveInteractorLabel("plain", false);\n    assert(std::string(node.lastInteractorLabel) == "plain");\n    node.saveInteractorLabel(node.lastInteractorLabel, false);\n    assert(std::string(node.lastInteractorLabel) == "plain");\n    node.saveInteractorLabel("\\"quoted\\" suffix", true);\n    assert(std::string(node.lastInteractorLabel) == "quoted");\n    node.saveInteractorLabel("\\"\\"", true);\n    assert(std::string(node.lastInteractorLabel).empty());\n    node.saveInteractorLabel(NULL, false); assert(node.lastInteractorLabel == NULL);\n}\n'
with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    cpp = tmp / "probe.cpp"
    exe = tmp / "probe"
    cpp.write_text(code)
    subprocess.run([*shlex.split(os.environ.get("CXX", "c++")), "-std=c++11",
                    *shlex.split(os.environ.get("CXXFLAGS", "")),
                    str(cpp), "-o", str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
