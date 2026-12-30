#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/dxui/ColormapNode.C').read_text()
assert 'std::unique_ptr<char[]> temp' in source
assert 'std::vector<char> storage' in source
assert 'FILE *fp = NULL;' in source
assert 'cmname = new char[STRLEN(path)+STRLEN(name)+5]' not in source
assert 'value = new char[length];' not in source
