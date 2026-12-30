#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/base/TextSelector.C').read_text()
assert 'struct XtStringFree' in source
assert 'std::string proposed(cp)' in source
assert 'catch (const std::bad_alloc &)' in source
assert 'char* proposed = new char[plen]' not in source
