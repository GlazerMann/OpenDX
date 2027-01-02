"""Regression checks for OpenDX build configuration."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


config = read("configure.ac")
functions = set(re.findall(r"\w+", " ".join(re.findall(r"AC_CHECK_FUNCS\(([^)]*)\)", config))))
assert {"gethostname", "strdup", "popen", "pclose"} <= functions
assert not functions.intersection("strcspn strerror strspn strtod strtol strtoul".split())
assert "HAVE_HCLXMINIT" in config
for name in ("HAVE_HCLXTINIT", "REQUIRES_BZERO_DECLARATION",
             "REQUIRES_GETHOSTNAME_DECLARATION"):
    assert name not in config + read("src/uipp/dxuilib/DXChild.C")
