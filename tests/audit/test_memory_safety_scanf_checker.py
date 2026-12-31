#!/usr/bin/env python3
"""Test the limited standalone scanf statement checker."""
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[2]
check = runpy.run_path(str(ROOT / "scripts/check-scanf-results.py"))["discarded_scanf_lines"]
for name in ("scanf", "sscanf", "fscanf", "vscanf", "vsscanf", "vfscanf"):
    assert list(check(f"void f() {{\n  {name}(arg);\n}}")) == [2]
    assert list(check(f"void f() {{ if ({name}(arg) == 1) use(); }}")) == []
    assert list(check(f"void f() {{\n int r =\n {name}(arg);\n use(r); }}")) == []
    assert list(check(f"void f() {{ return {name}(arg); }}")) == []
    assert list(check(f"void f() {{ /* {name}(arg); */ use(); }}")) == []
assert list(check('void f() { puts("sscanf(arg);"); }')) == []
assert list(check('void f() { puts(R"xx(\nsscanf(arg);\n)xx"); }')) == []
assert list(check("void f() {\n // comment\n sscanf(foo(1));\n}")) == [3]
assert list(check("void f() {\n value =\n sscanf(arg);\n}")) == []
