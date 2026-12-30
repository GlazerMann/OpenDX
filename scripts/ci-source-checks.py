#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Source-level checks executable without the OpenDX runtime."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd=ROOT, **kwargs):
    return subprocess.run(args, cwd=cwd, check=True, **kwargs)


def check_tracked_files():
    paths = run("git", "ls-files", "-z", stdout=subprocess.PIPE).stdout
    tracked = [Path(p.decode("utf-8", errors="surrogateescape"))
               for p in paths.split(b"\0") if p]
    sidecars = [path for path in tracked if path.name.startswith("._")]
    if sidecars:
        raise SystemExit("Tracked AppleDouble metadata:\n" +
                         "\n".join(str(path) for path in sidecars))
    bitmaps = [ROOT / path for path in tracked
               if path.parts[:2] == ("src", "uipp") and path.suffix == ".bm"]
    if not bitmaps:
        raise SystemExit("No tracked X11 bitmaps found")
    for bitmap in bitmaps:
        run("g++", "-std=c++14", "-Werror=narrowing", "-fsyntax-only",
            "-x", "c++", str(bitmap))
    print(f"Checked {len(bitmaps)} tracked X11 bitmap source files")


def check_parallel_mdf():
    src = ROOT / "src/exec/dxmods"
    template = src / "local.mk.in"
    with tempfile.TemporaryDirectory(prefix="opendx-mdf-") as temporary:
        build = Path(temporary)
        # The real MDF input only includes dxconfig.h. A minimal header tests
        # the recipes and preprocessor without needing configured libraries.
        (build / "include").mkdir()
        (build / "include/dxconfig.h").touch()
        # Slow competing preprocessing processes so their temporary files
        # overlap, making the historical shared-tmp.c race reproducible.
        cpp = build / "cpp.sh"
        cpp.write_text('#!/bin/sh\nsleep 0.1\nexec gcc -E "$@"\n')
        cpp.chmod(0o755)
        names = ("dx.mdf", "dxcm.mdf")
        args = ("make", "-f", str(template), "srcdir=" + str(src),
                "CPP=" + str(cpp), "AM_CPPFLAGS=-I" + str(build / "include"),
                "top_builddir=" + str(build), *names)
        run(*args, "-j1", cwd=build)
        serial = [(build / name).read_bytes() for name in names]
        if not all(b"MODULE AmbientLight" in data for data in serial):
            raise SystemExit("MDF generation omitted a known module")
        for _ in range(3):
            for name in names:
                (build / name).unlink()
            run(*args, "-j2", cwd=build)
            if serial != [(build / name).read_bytes() for name in names]:
                raise SystemExit("Serial and parallel MDF outputs differ")
            if any((build / name).exists() for name in
                   ("tmp.c", "tmp-dx.c", "tmp-dxcm.c", "tmp.mdf", "stripl.sed")):
                raise SystemExit("MDF recipe left intermediate files")
        # Changing a configured feature must invalidate both generated MDFs.
        (build / "include/dxconfig.h").write_text("#define HAVE_LIBMAGICK 1\n")
        run(*args, "-j2", cwd=build)
        for name, before in zip(names, serial):
            if (build / name).read_bytes() == before:
                raise SystemExit(f"{name} was not regenerated after configuration changed")
    print("Serial and parallel MDF generation match; header changes regenerate MDFs")


def main():
    run("sh", "-n", "configure")
    run("sh", "configure", "--help", stdout=subprocess.DEVNULL)
    check_tracked_files()
    check_parallel_mdf()
    run(sys.executable, "tests/generators/test_generation_determinism.py")


if __name__ == "__main__":
    main()
