#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Exercise the installed executive without launching the GUI.
set -euo pipefail

if [[ $# -ne 1 && ( $# -ne 2 || $2 != --headless ) ]]; then
    echo "Usage: $0 /path/to/staged/dx [--headless]" >&2
    exit 2
fi

# Portable timeout: use GNU/BSD timeout when present (Linux CI), otherwise
# run the command unbounded. Ignore Windows timeout.exe (different CLI),
# which is why we require --version support before using timeout(1).
run_with_timeout() {
    local secs=$1
    shift
    if command -v timeout >/dev/null 2>&1 && timeout --version >/dev/null 2>&1; then
        timeout "${secs}s" "$@"
    else
        "$@"
    fi
}

run_smoke_probe() {
    local description=$1 memory=$2 input=$3 probe_status=0
    printf '\n=== %s (-M %s) ===\n' "$description" "$memory"
    run_with_timeout 30 "$exec_path" -p 1 -M "$memory" < "$input" || probe_status=$?
    printf 'Probe exit status: %s\n' "$probe_status"
}

root=$(cd "$1" && pwd)
DXROOT="$root"
exec_path="$root/bin_linux/dxexec"
if [[ ${2:-} == --headless ]]; then
    case "$(uname -s)" in
        MINGW*|MSYS*)
            if command -v cygpath >/dev/null 2>&1; then
                DXROOT=$(cygpath -m "$root")
            fi
            # Prefer the documented MinGW install layout; fall back to a
            # search so a renamed ARCH directory still works.
            if [[ -x "$root/bin_mingw/dxexec.exe" ]]; then
                exec_path="$root/bin_mingw/dxexec.exe"
            elif [[ -x "$root/bin_mingw/dxexec" ]]; then
                exec_path="$root/bin_mingw/dxexec"
            else
                exec_path=$(find "$root" \( -name 'dxexec.exe' -o -name 'dxexec' \) -type f 2>/dev/null | head -n1 || true)
            fi
            ;;
    esac
else
    test -x "$root/bin_linux/dxui" || { echo "Missing executable: $root/bin_linux/dxui" >&2; exit 1; }
fi
export DXROOT DXEXECROOT="$DXROOT"

if [[ -z "${exec_path}" || ! -x "${exec_path}" ]]; then
    echo "Missing executable executive under $root" >&2
    echo "uname=$(uname -s)" >&2
    echo "Looking for dxexec / dxexec.exe:" >&2
    find "$root" \( -name 'dxexec' -o -name 'dxexec.exe' \) -print 2>/dev/null || true
    ls -la "$root"/bin_* 2>/dev/null || true
    exit 1
fi
test -s "$root/lib/dx.mdf" || { echo "Missing or empty module definitions: $root/lib/dx.mdf" >&2; exit 1; }

echo "Using executive: $exec_path"
echo "DXROOT=$DXROOT"

if version=$(run_with_timeout 30 "$exec_path" -v); then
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
# Exercise a broader set of pure-compute modules (no Display, no sample
# data files) so coverage builds see more of libdx and the executive.
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
cat > smoke.net <<'DX'
// --- basic arithmetic (legacy CI marker) ---
result = Compute("$0 + $1", 19, 23);
Echo("OPEN_DX_CI_RESULT", result);

// --- Enumerate: scalar and vector sequences ---
enum_s = Enumerate(0, 12, 3);
Echo("OPEN_DX_CI_ENUM_S", enum_s);
enum_v = Enumerate([0 0 0], [6 9 12], 3);
Echo("OPEN_DX_CI_ENUM_V", enum_v);

// --- Construct: regular grid without Display ---
grid = Construct([0 0 0], [1 1 1], [2 2 2], {0 1 2 3 4 5 6 7});
Echo("OPEN_DX_CI_GRID");

// --- Statistics on constructed data ---
mean, sd, var, min, max = Statistics(grid);
Echo("OPEN_DX_CI_STATS", min, max, mean);

// --- Compute normalization using stats ---
norm = Compute("$0 / ($1 - $2 + 1e-12)", grid, max, min);
Echo("OPEN_DX_CI_NORM");

// --- List / Select / Extract style operations ---
lst = List(1, 2, 3, 4, 5);
Echo("OPEN_DX_CI_LIST", lst);

// --- Format string construction ---
fmt = Format("cov=%d", 42);
Echo("OPEN_DX_CI_FORMAT", fmt);

// --- Inquire object properties ---
inq = Inquire(grid, "data counts");
Echo("OPEN_DX_CI_INQUIRE", inq);

// --- Collect / Select on simple objects ---
col = Collect(grid, norm);
Echo("OPEN_DX_CI_COLLECT");

// --- Switch / Route control flow ---
sw = Switch(1, 10, 20, 30);
Echo("OPEN_DX_CI_SWITCH", sw);

// --- Options attribute setting ---
opt = Options(grid, "cache", 1);
Echo("OPEN_DX_CI_OPTIONS");

// --- Mark / Remove attribute round-trip ---
marked = Mark(grid, "data");
Echo("OPEN_DX_CI_MARK");

// --- Export a small field (writes in working directory) ---
Export(grid, "ci_smoke_grid", "dx");
Echo("OPEN_DX_CI_EXPORT");

// --- Final marker ---
Echo("OPEN_DX_CI_DONE");
DX
if run_with_timeout 180 "$exec_path" -p 1 -M 256 < smoke.net > smoke.log 2>&1; then
    cat smoke.log
else
    status=$?
    cat smoke.log
    echo "Executive script smoke test failed (exit $status)" >&2
    if [[ ${DX_CI_DIAGNOSE_SMOKE:-0} == 1 ]]; then
        # Reuse prefixes of the failing script to isolate the first new module.
        sed '/^enum_s = /,$d' smoke.net > arithmetic.net
        sed '/^Echo("OPEN_DX_CI_ENUM_S",/,$d' smoke.net > enumerate.net
        sed '/^enum_v = /,$d' smoke.net > enumerate-echo.net
        run_smoke_probe 'Arithmetic through EOF' 128 arithmetic.net
        run_smoke_probe 'Arithmetic through EOF' 256 arithmetic.net
        run_smoke_probe 'Arithmetic and scalar Enumerate assignment' 256 enumerate.net
        run_smoke_probe 'Arithmetic and scalar Enumerate with Echo' 256 enumerate-echo.net

        printf '\n=== GDB backtrace for the full smoke script ===\n'
        run_with_timeout 60 gdb --batch --nx \
            -ex 'run -p 1 -M 256 < smoke.net' -ex 'thread apply all bt full' \
            --args "$exec_path" ||
            printf 'GDB exited with status %s\n' "$?" >&2
    fi
    exit "$status"
fi
if grep -Eq '^[[:space:]]*[0-9]+:[[:space:]]+ERROR:' smoke.log; then
    echo "Executive reported a module error during the smoke test" >&2
    exit 1
fi
grep -Eq 'OPEN_DX_CI_RESULT[^0-9]*42([^0-9]|$)' smoke.log ||
    { echo "Expected smoke-test result (42) was not found" >&2; exit 1; }
grep -Eq 'OPEN_DX_CI_INQUIRE[[:space:]]+8([[:space:]]|$)' smoke.log ||
    { echo "Expected Inquire data count (8) was not found" >&2; exit 1; }

# Additional coverage markers — each must appear if the corresponding
# module path executed successfully.
for marker in \
    OPEN_DX_CI_ENUM_S \
    OPEN_DX_CI_ENUM_V \
    OPEN_DX_CI_GRID \
    OPEN_DX_CI_STATS \
    OPEN_DX_CI_NORM \
    OPEN_DX_CI_LIST \
    OPEN_DX_CI_FORMAT \
    OPEN_DX_CI_COLLECT \
    OPEN_DX_CI_SWITCH \
    OPEN_DX_CI_OPTIONS \
    OPEN_DX_CI_MARK \
    OPEN_DX_CI_EXPORT \
    OPEN_DX_CI_DONE
do
    grep -Fq "$marker" smoke.log ||
        { echo "Expected coverage marker '$marker' was not found" >&2; exit 1; }
done

# Export should have produced a DX file in the working directory.
test -s ci_smoke_grid.dx ||
    { echo "Expected Export output ci_smoke_grid.dx was not created" >&2; exit 1; }
