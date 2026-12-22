#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
root=$(cd "${1:?Usage: $0 /path/to/installed/dx}" && pwd)
export DXROOT="$root" DXEXECROOT="$root" DXDATA="$root/samples/data"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
python3 "$root/samples/scripts/generate_grid.py" > python_grid.dx
for name in HeadlessBatch SyntheticTimeSeries PythonGridImport; do
    timeout 90s "$root/bin_linux/dxexec" -p 1 -M 128 < "$root/samples/scripts/$name" > "$name.log" 2>&1
    cat "$name.log"
    if grep -Ei '(^|[[:space:]])ERROR([[:space:]:]|$)' "$name.log"; then exit 1; fi
done
test -s synthetic_series.dx
test -s batch_surface.dx
python3 - <<'CHECK'
from pathlib import Path
for name in ("batch_surface", "python_grid"):
    width, height, frames = map(int, Path(name + ".size").read_text().strip().split("x"))
    pixels = Path(name + ".rgb").read_bytes()
    assert width == 320 and height > 0 and frames == 1, (width, height, frames)
    assert len(pixels) == width * height * 3
    assert len(set(pixels)) > 1
CHECK
