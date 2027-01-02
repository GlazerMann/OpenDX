"""Regression checks for OpenDX build configuration."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


for path in ("include/dx/arch.h", "src/uipp/base/UIConfig.h"):
    header = read(path)
    assert "sun4" not in header and "aviion" not in header
    assert "solaris" in header

for path in ("acinclude.m4", "dxsamples/acinclude.m4"):
    assert "sun4|aviion) AC_MSG_ERROR" in read(path)

launcher = read("bin/dx.in")
sun = launcher.split("  SunOS*)", 1)[1].split("  HP-UX*)", 1)[0]
for version, expected in [("4.1.4", 1), ("5.8", 0), ("5.11", 0)]:
    script = 'thisver="$1"\ncase SunOS in\n  SunOS*)' + sun + """
esac
test "$exarch" = solaris && test "$uiarch" = solaris
"""
    result = subprocess.run(["sh", "-c", script, "dx", version],
                            capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})
    assert result.returncode == expected, result
    if expected:
        assert "no longer supported" in result.stderr
