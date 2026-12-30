#!/usr/bin/env python3
"""Focused scanf regression checks, runnable without a full OpenDX build."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/uipp/dxuilib/PostScriptImageFormat.C").read_text()

assert 'orient=%127[^ ]' in source
assert '"%63s%n", psize, &consumed' in source
assert "isspace((unsigned char)cp[consumed])" in source
assert 'sscanf (cp, "%s", psize)' not in source
