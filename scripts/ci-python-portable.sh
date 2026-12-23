#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Exercise native code with distribution SWIG even where PyPI lacks build wheels.
set -euo pipefail
export DXROOT="${1:?supply installed dx directory}"
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
libs=("$DXROOT"/lib_*/libDXL.so "$DXROOT"/lib_*/libDXL.dylib)
dir=
for lib in "${libs[@]}"; do
    if [[ -f $lib ]]; then
        test -z "$dir"
        dir=$(dirname "$lib")
    fi
done
test -n "$dir"
mkdir "$temp/DX"
cp py-opendx/DX/*.py "$temp/DX/"
swig -python -noproxy -I"$DXROOT/include" -o "$temp/wrap.c" py-opendx/DX/DXL.i
inc=$(python3 -c 'import sysconfig; print(sysconfig.get_path("include"))')
flags=(-shared -fPIC)
if [[ $(uname -s) == Darwin ]]; then
    flags=(-bundle -undefined dynamic_lookup)
    export DYLD_LIBRARY_PATH="$dir${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
else
    export LD_LIBRARY_PATH="$dir${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
cc "${flags[@]}" -I"$inc" -I"$DXROOT/include" "$temp/wrap.c" \
    -L"$dir" -lDXL -o "$temp/DX/_native.so"
PYTHONPATH="$temp" python3 -c 'from DX import DXL, DXServer; assert DXL.DXL_OK == 1'
PYTHONPATH="$temp" python3 -m pytest -q py-opendx/tests/test_server.py
