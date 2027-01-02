"""Regression checks for OpenDX build configuration."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


header = read("include/dx/arch.h")
assert "DXD_PRINTF_RETURNS_COUNT" not in header
for flags, expected in [
    ([], False),
    (["HAVE_POPEN"], False),
    (["HAVE_PCLOSE"], False),
    (["HAVE_POPEN", "HAVE_PCLOSE"], True),
    (["HAVE__POPEN", "HAVE__PCLOSE"], True),
    (["HAVE__POPEN"], False),
    (["ibm6000"], False),
]:
    result = subprocess.check_output(
        ["cc", "-E", "-dM", "-x", "c", *["-D" + f for f in flags],
         "include/dx/arch.h"], cwd=ROOT, text=True
    )
    assert ("#define DXD_POPEN_OK 1" in result.splitlines()) == expected, flags
