#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
if [[ $# -ne 1 ]]; then
    echo "Usage: $0 /absolute/installed/prefix" >&2
    exit 2
fi
prefix=$(cd "$1" && pwd)
export PATH="$prefix/bin:$PATH" DXROOT="$prefix/dx"
source_dir=$(cd "$(dirname "$0")/../dxsamples-4.4.0" && pwd)
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
cd "$source_dir"
autoreconf -fi
./configure --prefix="$prefix" --without-javadx
make -j2
test ! -e "$prefix/dx/samples"
make install DESTDIR="$stage"
make install DESTDIR="$stage"
test ! -e "$prefix/dx/samples"
root="$stage$prefix/dx/samples"
test -s "$root/programs/AutoColor.net"
test -L "$root/programs/SIMPLE/AutoColor.net"
test -f "$root/programs/SIMPLE/AutoColor.net"
test -s "$root/callmodule/makefile"
test -s "$root/program_guide/makefile"
test -s "$root/stereo/src/makefile"
make uninstall DESTDIR="$stage"
if find "$stage" \( -type f -o -type l \) -print | grep .; then
    echo "Staged files remain after uninstall" >&2
    exit 1
fi
test ! -e "$prefix/dx/samples"
