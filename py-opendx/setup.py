# SPDX-License-Identifier: MIT
"""Build against a matching, separately installed shared OpenDX."""
import os
from pathlib import Path
import subprocess

from setuptools import Extension, setup
from setuptools.command.build_ext import build_ext
from setuptools.errors import SetupError


class DXBuild(build_ext):
    def build_extension(self, ext):
        dxroot = os.environ.get("DXROOT")
        if not dxroot:
            raise SetupError("DXROOT is unset or empty. Run export DXROOT=/path/to/prefix/dx.")
        root = Path(dxroot).resolve()
        inc = root / "include"
        if not (inc / "dxl.h").is_file():
            raise SetupError(f"Missing {inc / 'dxl.h'}. Set DXROOT to the installed dx directory.")

        launcher = root / "bin" / "dx"
        if not (launcher.is_file() and os.access(launcher, os.X_OK)):
            raise SetupError(
                f"No executable dx launcher at {launcher}. Check DXROOT and reinstall OpenDX."
            )
        config = inc / "dxconfig.h"
        headless = config.is_file() and "#define DX_HEADLESS 1" in config.read_text().splitlines()
        has_ui = any(ui.is_file() and os.access(ui, os.X_OK) for ui in root.glob("bin_*/dxui"))
        if headless or not has_ui:
            raise SetupError(
                f"DXROOT={root} does not contain an X11-enabled OpenDX installation. "
                "Install OpenDX built with --with-x --enable-shared, including the "
                "dxui executable. The --without-x build omits DXLink."
            )

        dxlibdir = os.environ.get("DXLIBDIR")
        folders = [Path(dxlibdir).resolve()] if dxlibdir else sorted(root.glob("lib_*"))
        libs = [folder for folder in folders if any(
            (folder / filename).is_file() for filename in ("libDXL.so", "libDXL.dylib"))]
        if not libs:
            location = folders[0] if dxlibdir else f"{root}/lib_* (DXLIBDIR is unset or empty)"
            raise SetupError(
                f"No shared libDXL.so or libDXL.dylib found in {location}. "
                "Install OpenDX built with --with-x --enable-shared and set DXLIBDIR "
                "to the directory containing the shared library."
            )
        if len(libs) > 1:
            raise SetupError(
                f"Multiple shared DXLink library directories found under {root}. "
                "Set DXLIBDIR to the directory for the intended OpenDX architecture."
            )

        ext.include_dirs = [str(inc)]
        ext.library_dirs = [str(libs[0])]
        ext.runtime_library_dirs = [str(libs[0])]
        ext.depends = [str(inc / "dxl.h")]
        super().build_extension(ext)

    def swig_sources(self, sources, extension):
        target = Path(self.build_temp) / "DXL_wrap.c"
        target.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([self.swig or "swig", "-python", "-noproxy",
                        "-I" + extension.include_dirs[0], "-o", str(target),
                        "DX/DXL.i"], check=True)
        return [str(target)]


setup(cmdclass={"build_ext": DXBuild},
      ext_modules=[Extension("DX._native", ["DX/DXL.i"], libraries=["DXL"])])
