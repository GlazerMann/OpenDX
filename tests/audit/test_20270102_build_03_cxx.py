"""Regression checks for OpenDX build configuration."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


config = read("configure.ac") + read("acinclude.m4")
base = read("src/uipp/base/defines.h")
for flag in ("CXX_HAS_TRUE", "CXX_HAS_FALSE", "DX_STREAM_O2", "HAVE_IOSTREAM_H"):
    assert flag not in config + base, flag
assert "#include <iostream>" in base
assert "DX_NEEDS_STDCXX" in config
assert "std::stringstream tmpstr;" in read("src/uipp/prompter/GARCommand.C")
assert "#include <fstream>" in read("src/uipp/prompter/Browser.h")
