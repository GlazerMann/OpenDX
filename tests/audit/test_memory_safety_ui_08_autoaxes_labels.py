#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/dxuilib/AutoAxesDialog.C').read_text()
assert 'std::vector<String> labels' in source
assert 'delete[] labels[j]' in source
assert 'sval = new String[count+1]' not in source
