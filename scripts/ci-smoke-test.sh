#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Exercise the installed executive without launching the GUI.
set -euo pipefail

if [[ $# -ne 1 && ( $# -ne 2 || $2 != --headless ) ]]; then
    echo "Usage: $0 /path/to/staged/dx [--headless]" >&2
    exit 2
fi

root=$(cd "$1" && pwd)
DXROOT="$root"
exec_path="$root/bin_linux/dxexec"
if [[ ${2:-} == --headless ]]; then
    case "$(uname -s)" in
        MINGW*|MSYS*)
            DXROOT=$(cygpath -m "$root")
            exec_path="$root/bin_mingw/dxexec.exe"
            ;;
    esac
else
    test -x "$root/bin_linux/dxui" || { echo "Missing executable: $root/bin_linux/dxui" >&2; exit 1; }
fi
export DXROOT DXEXECROOT="$DXROOT"
test -x "$exec_path" || { echo "Missing executable: $exec_path" >&2; exit 1; }
test -s "$root/lib/dx.mdf" || { echo "Missing or empty module definitions: $root/lib/dx.mdf" >&2; exit 1; }

if version=$(timeout 30s "$exec_path" -v); then
    printf '%s\n' "$version"
else
    status=$?
    printf '%s\n' "$version"
    echo "Executive version check failed (exit $status)" >&2
    exit "$status"
fi
grep -Fq 'Open Visualization Data Explorer Executive, version' <<<"$version" ||
    { echo "Expected executive version banner was not found" >&2; exit 1; }

# Feed a real script to the executive, not merely --help. EOF terminates
# script mode after work is complete. Use one processor and a bounded arena.
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
cat > smoke.net <<'DX'
result = Compute("$0 + $1", 19, 23);
Echo("OPEN_DX_CI_RESULT", result);
DX
if timeout 90s "$exec_path" -p 1 -M 128 < smoke.net > smoke.log 2>&1; then
    cat smoke.log
else
    status=$?
    cat smoke.log
    echo "Executive script smoke test failed (exit $status)" >&2
    exit "$status"
fi
grep -Eq 'OPEN_DX_CI_RESULT[^0-9]*42([^0-9]|$)' smoke.log ||
    { echo "Expected smoke-test result (42) was not found" >&2; exit 1; }
