#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail

if [[ $# != 2 ]]; then
    echo "Usage: $0 BUILD_DIRECTORY INSTALLED_DX_DIRECTORY" >&2
    exit 2
fi

test_source="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/test_libdx_api.c"
build_dir="$(cd -- "$1" && pwd)"
dx_root="$(cd -- "$2" && pwd)"
temp_dir="$(mktemp -d)"
trap 'rm -rf -- "$temp_dir"' EXIT

cd "$build_dir"
# Use libtool's dependency information for both headless and X-enabled builds.
bash ./libtool --tag=CC --mode=link "${CC:-cc}" -std=gnu11 --coverage \
    -I"$dx_root/include" "$test_source" src/exec/libDXcallm.la \
    -o "$temp_dir/test-libdx-api"

cd "$temp_dir"
DXROOT="$dx_root" DXEXECROOT="$dx_root" LC_ALL=C ./test-libdx-api
