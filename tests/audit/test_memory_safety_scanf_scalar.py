#!/usr/bin/env python3
"""Focused scanf regression checks, runnable without a full OpenDX build."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/uipp/dxui/ScalarNode.C").read_text()

start = source.index('boolean ScalarNode::cfgParseLocalContinuousComment(')
source = source[start:]
assert 'local continuous: value = %d, mode = %31s' in source
assert 'local continuous[0]: value = %d, mode = %31s' in source
assert 'local continuous: value = %d, mode = %s' not in source
assert 'local continuous[0]: value = %d, mode = %s' not in source
