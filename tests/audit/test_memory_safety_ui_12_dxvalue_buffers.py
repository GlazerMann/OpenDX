#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/base/DXValue.C').read_text()
assert 'std::string normalized' in source
assert 'std::vector<char> scratch' in source
assert 'std::string value("[")' in source
assert 'std::vector<char> storage' in source
assert 'new char[STRLEN(this->string) + 1024]' not in source
assert 'new char[cnt+3]' not in source
assert 'new char[32 * new_dim]' not in source
assert 'new char [listlen + itemlen + position + 4]' not in source
assert 'newlist= new char[len + 1]' not in source
