#!/usr/bin/env python3
"""Regression checks for the UI resource-management change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

source = (ROOT / 'src/uipp/dxuilib/Network.C').read_text()
assert 'message += nodes->getStringKey(i)' in source
assert 'message.c_str()' in source
assert 'new char [STRLEN(msg) + 128 * count]' not in source
