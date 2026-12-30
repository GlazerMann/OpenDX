#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/dxui/ScalarListNode.C').read_text()
assert 'std::string value("{ ")' in source
assert 'std::unique_ptr<char[]> vec' in source
assert 'catch (const std::bad_alloc &)' in source
assert 'char *value = new char[CHUNK]' not in source
