#!/usr/bin/env python3
"""Focused scanf regression checks, runnable without a full OpenDX build."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/exec/dxmods/parse.c").read_text()

assert 'bcount = 0;\n\tif ((sscanf(icp, tempcontrol, tempspace, &bcount)' in source
assert 'bcount = 0;\n\t    if ((sscanf(icp, tempcontrol, &bcount)' in source
