"""Regression checks for OpenDX build configuration."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


config = read("configure.ac") + read("acinclude.m4")
for name in ("DX_XLIBS", "DX_CYGWIN_MOUNTS", "AC_UTILS_UNIQUIFY", "buildlibdx"):
    assert name.lower() not in config.lower(), name
assert "libDX.la libDXcallm.la" in read("src/exec/Makefile.am")
assert "DX_CHECK_TYPE" in config
