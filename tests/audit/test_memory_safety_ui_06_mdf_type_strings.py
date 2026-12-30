#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/dxui/ParameterDefinition.C').read_text()
assert 'std::string types;' in source
assert 'return DuplicateString(mdf.c_str())' in source
assert 'new char[64 * typecnt]' not in source
