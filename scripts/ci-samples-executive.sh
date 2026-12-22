#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
if [[ $# -ne 1 ]]; then
    echo "Usage: $0 /path/to/installed/dx" >&2
    exit 2
fi
root=$(cd "$1" && pwd)
export DXROOT="$root" DXEXECROOT="$root" DXDATA="$root/samples/data" DXMACROS="$root/samples/macros"
executive="$root/bin_linux/dxexec"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
run_sample() {
    local name=$1
    if ! timeout 90s "$executive" -p 1 -M 128 < "$root/samples/scripts/$name" > "$name.log" 2>&1; then
        cat "$name.log"
        return 1
    fi
    cat "$name.log"
    if grep -Ei '(^|[[:space:]])ERROR([[:space:]:]|$)' "$name.log"; then
        echo "Executive reported an error in $name" >&2
        return 1
    fi
}
run_sample Enumerate
grep -Eq 'list.*0[^0-9]+6[^0-9]+12' Enumerate.log
run_sample Statistics
grep -F 'min and max' Statistics.log
run_sample Export
test -s isosurface.dx
# Reimport the actual generated data and assert that a valid field is returned.
cat > verify.net <<'DX'
field = Import("isosurface.dx");
checked = Verify(field);
empty = Inquire(checked, "is empty");
Echo("SAMPLE_EXPORT_OK", empty);
DX
timeout 90s "$executive" -p 1 -M 128 < verify.net > verify.log 2>&1
cat verify.log
if grep -Ei '(^|[[:space:]])ERROR([[:space:]:]|$)' verify.log; then exit 1; fi
grep -Eq 'SAMPLE_EXPORT_OK[^0-9]*0([^0-9]|$)' verify.log
