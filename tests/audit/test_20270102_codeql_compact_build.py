"""Check the CodeQL build profile without compiling OpenDX or installing packages."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "scripts" / "ci-linux.sh"
WORKFLOWS = ROOT / ".github" / "workflows"

MOCK_CONFIGURE = r"""#!/bin/bash
set -euo pipefail
printf 'configure %s\n' "$*" >> "$BUILD_LOG"
headless=0
opengl=1
hdf=0
for option; do
  case "$option" in
    --without-x) headless=1 ;;
    --with-x) headless=0 ;;
    --without-opengl) opengl=0 ;;
    --with-opengl) opengl=1 ;;
    --with-hdf) hdf=1 ;;
    --without-hdf) hdf=0 ;;
  esac
done
mkdir -p include
{
  if [[ "$headless" == 1 ]]; then
    echo '#define DX_HEADLESS 1'
  else
    echo '#define HAVE_LIBXM 1'
  fi
  if [[ "$headless" == 1 || "$opengl" == 0 ]]; then
    if [[ ${MOCK_MISSING_NOGL:-0} != 1 ]]; then
      echo '#define DX_NO_OPENGL 1'
    fi
  else
    echo '#define HAVE_LIBGL 1'
    echo '#define HAVE_LIBGLU 1'
  fi
  if [[ "$hdf" == 1 ]]; then
    echo '#define HAVE_LIBDF 1'
  fi
  printf '%s\n' "${MOCK_UNEXPECTED_DEFINE:-}"
} > include/dxconfig.h
"""

MOCK_COMMAND = r"""#!/bin/bash
set -eu
printf '%s %s\n' "${0##*/}" "$*" >> "$BUILD_LOG"
"""


class CompactBuild(unittest.TestCase):
    def build(self, compact, *args, **extra):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            commands = work / "bin"
            commands.mkdir()
            for name in ("sudo", "autoreconf", "make"):
                path = commands / name
                path.write_text(MOCK_COMMAND)
                path.chmod(0o755)
            configure = work / "configure"
            configure.write_text(MOCK_CONFIGURE)
            configure.chmod(0o755)
            log = work / "build.log"
            env = os.environ.copy()
            env.update(
                PATH=str(commands) + os.pathsep + env["PATH"],
                RUNNER_TEMP=directory,
                BUILD_LOG=str(log),
                DX_CODEQL_COMPACT="1" if compact else "0",
                DX_HEADLESS="0",
                DX_PREPARED="",
                DX_CAPTURE_COMPILATION="0",
                DX_DEFER_SMOKE="1",
                MOCK_MISSING_NOGL="0",
                MOCK_UNEXPECTED_DEFINE="",
            )
            env.update(extra)
            result = subprocess.run(
                ["bash", str(BUILD), *args], cwd=work, env=env,
                check=False, text=True, capture_output=True,
            )
            lines = log.read_text().splitlines() if log.exists() else []
            return result, lines

    def test_compact_flags_and_checks(self):
        result, lines = self.build(True, "--with-hdf", "--with-x")
        self.assertEqual(result.returncode, 0, result.stderr)
        configure = next(line.split() for line in lines if line.startswith("configure "))
        for option in (
            "--without-x", "--without-opengl", "--without-hdf", "--without-cdf",
            "--without-netcdf", "--without-tiff", "--without-magick",
            "--without-javadx", "--without-gif", "--disable-installhtml",
            "--enable-shared", "--disable-static",
        ):
            self.assertIn(option, configure)
        self.assertGreater(configure.index("--without-hdf"), configure.index("--with-hdf"))
        self.assertGreater(configure.index("--without-x"), configure.index("--with-x"))
        packages = next(line.split() for line in lines if line.startswith("sudo apt-get install"))
        for package in ("libmotif-dev", "libx11-dev", "libgl1-mesa-dev", "libglu1-mesa-dev"):
            self.assertNotIn(package, packages)
        self.assertIn("make -j2", lines)
        self.assertIn("make check", lines)
        self.assertIn("make install", lines)

    def test_standard_build_unchanged(self):
        result, lines = self.build(False, "--with-hdf")
        self.assertEqual(result.returncode, 0, result.stderr)
        configure = next(line.split() for line in lines if line.startswith("configure "))
        self.assertIn("--with-x", configure)
        self.assertEqual(configure[-1], "--with-hdf")
        self.assertNotIn("--without-opengl", configure)
        self.assertNotIn("--disable-static", configure)
        self.assertIn("make check", lines)
        packages = next(line.split() for line in lines if line.startswith("sudo apt-get install"))
        self.assertIn("libgl1-mesa-dev", packages)

    def test_existing_headless_build_unchanged(self):
        result, lines = self.build(False, DX_HEADLESS="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        configure = next(line.split() for line in lines if line.startswith("configure "))
        self.assertIn("--without-x", configure)
        self.assertNotIn("--disable-static", configure)
        self.assertIn("make check", lines)

    def test_missing_opengl_patch_fails_before_build(self):
        result, lines = self.build(True, MOCK_MISSING_NOGL="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requires --without-opengl", result.stderr)
        self.assertFalse(any(line.startswith("make ") for line in lines))

    def test_unexpected_features_fail_before_build(self):
        for feature in ("HAVE_LIBGL", "HAVE_LIBDF", "HAVE_LIBNETCDF",
                        "HAVE_LIBGIF", "DX_DISABLE_SYSTEM_MODULE",
                        "DX_DISABLE_DYNAMIC_MODULES"):
            with self.subTest(feature=feature):
                result, lines = self.build(True, MOCK_UNEXPECTED_DEFINE=f"#define {feature} 1")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Unexpected feature configuration", result.stderr)
                self.assertFalse(any(line.startswith("make ") for line in lines))

    def test_only_isolated_queries_choose_compact(self):
        for name in (
            "command-line-injection", "intensive", "path-injection",
            "system-data-exposure", "uncontrolled-allocation-size",
            "uncontrolled-process-operation",
        ):
            with self.subTest(name=name):
                workflow = (WORKFLOWS / f"codeql-{name}.yml").read_text()
                self.assertIn("query_id:", workflow)
                self.assertIn("full_build:", workflow)
                self.assertIn("compact_build:", workflow)
        for name in ("codeql", *(f"codeql-standard-{n}" for n in range(2, 6)),
                     "codeql-hdf5", "codeql-native-examples"):
            workflow = (WORKFLOWS / f"{name}.yml").read_text()
            self.assertNotIn("compact_build:", workflow)


if __name__ == "__main__":
    unittest.main()
