#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
repo=$(pwd)
export DXROOT="$RUNNER_TEMP/odx/dx"
export PATH="$RUNNER_TEMP/odx/bin:$PATH"
export DXLIBDIR="$DXROOT/lib_linux"
export LD_LIBRARY_PATH="$DXLIBDIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
test -f "$DXLIBDIR/libDXL.so"
test -f "$DXROOT/include/dxl.h"
test -x "$RUNNER_TEMP/odx/bin/dx"
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
python3 -m venv "$temp/build"
"$temp/build/bin/python3" -m pip install build
"$temp/build/bin/python3" -m build --outdir "$temp/dist" py-opendx
python3 -m venv "$temp/check"
python="$temp/check/bin/python3"
cd "$temp"
"$python" -m pip install dist/*.whl pytest pytest-cov
"$python" -m pip check
"$python" -I - <<'PY'
import importlib.metadata
import pathlib
import sys
import tarfile
from DX import DXL, DXServer, _native

for module in (DXL, DXServer, _native):
    assert pathlib.Path(module.__file__).is_relative_to(sys.prefix)
assert importlib.metadata.version("py-opendx")
with tarfile.open(next(pathlib.Path("dist").glob("*.tar.gz"))) as archive:
    paths = {name.partition("/")[2] for name in archive.getnames()}
    assert {"LICENSE", "DX/DXL.i", "tests/test_native.py", "docs/INSTALL"} <= paths
    assert not any(name.endswith((".so", ".pyc")) for name in paths)
PY
"$python" -m pip freeze >> "$GITHUB_STEP_SUMMARY"
if [[ ${DX_TEST_GUI:-0} == 1 ]]; then
    timeout -k 10s 120s xvfb-run -a "$python" -I -m pytest -q \
        "$repo/py-opendx/tests/test_executive.py::test_embedded_display"
else
    export DX_TEST_EXECUTIVE=1
    timeout -k 10s 240s "$python" -I -m pytest -q --cov=DX --cov-report=term-missing \
        "$repo/py-opendx/tests" -k 'not embedded_display'
fi
