#!/usr/bin/env bash
# Run after autoreconf -fi. No actual executive compilation is required.
set -euo pipefail
source_dir=$(cd "$(dirname "$0")/../../dxsamples-4.4.0" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
prefix="$work/parent/dx-named-component/install"
mkdir -p "$prefix/dx/include/dx" "$prefix/dx/lib_linux" "$prefix/bin" "$work/build"
touch "$prefix/dx/lib_linux/arch.mak"
cat > "$prefix/bin/dx" <<'DX'
#!/bin/sh
case "$1" in
  -whereami) printf 'installed in %s/dx\n' "$(cd "$(dirname "$0")/.." && pwd)";;
  -whicharch) echo linux;;
  *) exit 1;;
esac
DX
chmod +x "$prefix/bin/dx"
cd "$work/build"
"$source_dir/configure" --with-dxroot="$prefix/dx" --without-javadx
grep -F "prefix = $prefix" Makefile
grep -F "BASE = $prefix/dx" callmodule/localmk
if "$source_dir/configure" --with-dxroot="$work/missing" --without-javadx; then
    echo "Missing OpenDX root was accepted" >&2
    exit 1
fi
