#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/dxui/Node.C').read_text()
assert 'std::unique_ptr<char[]> outputs' in source
assert 'std::string assignment(pname.data())' in source
assert 'new char[STRLEN(__indent) + STRLEN(name) + 16]' not in source
assert 'new char[pname_size + STRLEN(pval) + 2]' not in source
