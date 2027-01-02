"""Regression checks for OpenDX build configuration."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


header = read("include/dx/arch.h")
flags = set(re.findall(r"^#\s*define\s+(\w+)", header, re.M))
removed = set("""DXD_FIXEDSIZES
DXD_SYSERRLIST_DECL
DXD_HAS_UNISTD_H
DXD_HAS_SYSCONF
DXD_HAS_SYSCONFIG
DXD_HAS_SIGDANGER
DXD_EXEC_STATUS_DISPLAY
DXD_SELECTPTR_DEFINED
DXD_SOCKET_WINSOCKETS_OK
DXD_LACKS_ANY_REGCMP
DXD_HW_TMESH_ORIENT_SENSITIVE
DXD_HW_ALPHA_CNTNS
DXD_HW_SPECIAL_GAMMA_COMPENSATION F_CHAR_READY CHAR_READY""".split())
assert not removed & flags, removed & flags
assert {"DXD_HW_ALPHA_POSNS", "DXD_HAS_WINSOCKETS"} <= flags
