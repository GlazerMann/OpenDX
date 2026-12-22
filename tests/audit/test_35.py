#!/usr/bin/env python3
"""Exercise the real configure compiler-compatibility probes."""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
C_BEGIN = "# Keep legacy tentative definitions working with compilers defaulting to"
CXX_BEGIN = "# OpenDX C++ compatibility mode (begin)."
END = "# OpenDX C++ compatibility mode (end)."

# Keep the actual Autoconf prologue, including its compiler detection,
# compile helpers, and logging context. Stop after the compatibility
# probes, before the X11/Motif and optional-format dependency checks.
# CI runs this test again after autoreconf, covering configure.ac as well.
configure = (ROOT / "configure").read_text(encoding="latin-1")
for marker in (C_BEGIN, CXX_BEGIN, END):
    assert configure.count(marker) == 1, f"Missing or duplicate marker: {marker}"
prefix, block = configure.split(C_BEGIN, 1)
block, _ = block.split(END, 1)
assert CXX_BEGIN in block, "Compiler compatibility blocks are out of order"

cc = shlex.split(os.environ.get("CC", "cc"))
cxx = shlex.split(os.environ.get("CXX", "c++"))

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    drivers = []

    def wrapper(compiler, name, default, extra=()):
        """Emulate compiler defaults; later explicit options can override them."""
        script = path / name
        script.write_text("#!/bin/sh\nexec "
                          + shlex.join([*compiler, "-std=" + default, *extra])
                          + ' "$@"\n')
        script.chmod(0o755)
        return shlex.quote(str(script))

    c11 = wrapper(cc, "cc11", "gnu11", ("-fno-common",))
    c17 = wrapper(cc, "cc17", "gnu17", ("-fno-common",))
    c23 = wrapper(cc, "cc23", "gnu2x", ("-fno-common",))
    cpp98 = wrapper(cxx, "cxx98", "gnu++98")
    cpp14 = wrapper(cxx, "cxx14", "gnu++14")
    cpp17 = wrapper(cxx, "cxx17", "gnu++17")
    cpp20 = wrapper(cxx, "cxx20", "gnu++20")

    def case(name, *, cc=c11, cxx=cpp14, cflags="-O1",
             cxxflags="-O1", cppflags="", gcc="yes", gxx="yes",
             expected_c="-O1 -fcommon", expected_cxx="-O1"):
        drivers.append(shlex.join([
            "dx_case", name, cc, cxx, cflags, cxxflags, cppflags,
            gcc, gxx, expected_c, expected_cxx,
        ]) + " || exit 1")

    # Run the original C++ test cases with the C policy held fixed.
    def cxx_case(name, default, flags="-O1", cppflags="", extra="", gxx="yes",
                 expected="-O1"):
        case(name, cxx=default + extra, cflags="-O1 -std=gnu11 -fcommon",
             cxxflags=flags, cppflags=cppflags, gxx=gxx,
             expected_c="-O1 -std=gnu11 -fcommon", expected_cxx=expected)

    cxx_case("cxx-default-17", cpp17, expected="-O1 -std=gnu++14")
    cxx_case("cxx-default-20", cpp20, expected="-O1 -std=gnu++14")
    cxx_case("cxx-default-14", cpp14)
    cxx_case("cxx-default-98", cpp98)
    cxx_case("cxx-explicit-11", cpp20, flags="-g -std=c++11",
             expected="-g -std=c++11")
    cxx_case("cxx-explicit-17", cpp17, flags="-g -std=gnu++17",
             expected="-g -std=gnu++17")
    cxx_case("cxx-cppflags", cpp17, cppflags="-std=c++14")
    cxx_case("cxx-compiler-command", cpp17, extra=" -std=c++14")
    cxx_case("cxx-ansi", cpp17, flags="-O1 -ansi", expected="-O1 -ansi")
    cxx_case("cxx-non-gnu", cpp17, gxx="no")

    # Verify the C defaults and that explicit policy choices are preserved.
    # Hold the C++ policy fixed so C-specific CPPFLAGS are not probed as C++.
    def c_case(name, default=c11, flags="-O1", cppflags="", extra="", gcc="yes",
               expected="-O1 -fcommon"):
        case(name, cc=default + extra, cflags=flags, cppflags=cppflags,
             gcc=gcc, cxxflags="-O1 -std=gnu++14",
             expected_c=expected, expected_cxx="-O1 -std=gnu++14")

    c_case("c-default-11")
    c_case("c-default-17", c17)
    c_case("c-default-23", c23, expected="-O1 -fcommon -std=gnu11")
    c_case("c-explicit-23", c23, flags="-O1 -std=gnu2x",
           expected="-O1 -std=gnu2x -fcommon")
    c_case("c-explicit-11", c23, flags="-O1 -std=gnu11",
           expected="-O1 -std=gnu11 -fcommon")
    c_case("c-cppflags-std", c23, cppflags="-std=gnu11")
    c_case("c-compiler-command-std", c23, extra=" -std=gnu11")
    c_case("c-ansi", c23, flags="-O1 -ansi", expected="-O1 -ansi -fcommon")
    c_case("c-explicit-common", flags="-O1 -fcommon", expected="-O1 -fcommon")
    c_case("c-explicit-no-common", flags="-O1 -fno-common", expected="-O1 -fno-common")
    c_case("c-cppflags-no-common", cppflags="-fno-common", expected="-O1")
    c_case("c-compiler-command-common", extra=" -fcommon", expected="-O1")
    c_case("c-non-gnu", c23, gcc="no", expected="-O1")
    case("combined-new-defaults", cc=c23, cxx=cpp20,
         expected_c="-O1 -fcommon -std=gnu11", expected_cxx="-O1 -std=gnu++14")

    # Initialize Autoconf once, then execute each real probe in its own
    # subshell. This avoids rerunning libtool detection for every case.
    driver = r'''
dx_case ()
(
    dx_name=$1
    CC=$2 CXX=$3 CFLAGS=$4 CXXFLAGS=$5 CPPFLAGS=$6 GCC=$7 GXX=$8
    dx_check_compiler_modes
    if test "$CFLAGS" != "$9" || test "$CXXFLAGS" != "${10}"; then
        printf '%s\n' "$dx_name: unexpected compiler flags" \
            "CFLAGS:   $CFLAGS (expected $9)" \
            "CXXFLAGS: $CXXFLAGS (expected ${10})" >&2
        exit 1
    fi
    printf '%s\n' "Passed: $dx_name"
)
'''
    script = path / "configure-probe"
    script.write_text(
        prefix + "dx_check_compiler_modes ()\n{\n" + C_BEGIN + block
        + "\n}\n" + driver + "\n" + "\n".join(drivers) + "\nexit 0\n",
        encoding="latin-1",
    )
    work = path / "build"
    work.mkdir()
    # The sanitizer flags used by the other audit tests are immaterial
    # here; start compiler detection from ordinary flags.
    env = dict(os.environ, CC=shlex.join(cc), CXX=shlex.join(cxx),
               CFLAGS="-O1", CXXFLAGS="-O1", CPPFLAGS="", LDFLAGS="", LIBS="")
    result = subprocess.run(
        ["sh", str(script), "--srcdir=" + str(ROOT), "--disable-dependency-tracking"],
        cwd=work, env=env, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, timeout=90,
    )
    if result.returncode:
        print(result.stdout)
        raise SystemExit(result.returncode)
    assert result.stdout.count("Passed: ") == len(drivers), result.stdout

    # Verify the selected modes actually compile the legacy language
    # constructs and link tentative definitions, rather than only
    # comparing flag strings.
    subprocess.run(
        [*shlex.split(cpp17), "-O1", "-std=gnu++14",
         "-x", "c++", "-fsyntax-only", "-"],
        input="#define byte signed char\n#include <iostream>\nint main() {}\n",
        text=True, check=True,
    )
    (path / "one.c").write_text("int shared;\nint oldstyle(x) int x; { return x; }\n")
    (path / "two.c").write_text("int shared;\nint main(void) { return shared; }\n")
    subprocess.run(
        [*shlex.split(c23), "-O1", "-fcommon", "-std=gnu11",
         str(path / "one.c"), str(path / "two.c"), "-o", str(path / "probe")],
        check=True,
    )
    subprocess.run([str(path / "probe")], check=True)
    print(f"Passed {len(drivers)} compiler-compatibility cases")
