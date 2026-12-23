# SPDX-License-Identifier: MIT
"""Build against a matching, separately installed shared OpenDX."""
import os
from pathlib import Path
import subprocess

from setuptools import Extension, setup
from setuptools.command.build_ext import build_ext


class DXBuild(build_ext):
    def build_extension(self, ext):
        root = Path(os.environ.get("DXROOT", "/usr/local/dx")).resolve()
        inc = root / "include"
        if not (inc / "dxl.h").is_file():
            raise RuntimeError(f"Missing {inc}/dxl.h. Set DXROOT to the installed dx directory.")
        if os.environ.get("DXLIBDIR"):
            folders = [Path(os.environ["DXLIBDIR"]).resolve()]
        else:
            folders = sorted(root.glob("lib_*"))
        libs = [folder for folder in folders if any(
            (folder / filename).is_file() for filename in ("libDXL.so", "libDXL.dylib"))]
        if len(libs) != 1:
            raise RuntimeError("Install shared DXLink and set DXLIBDIR to its library directory.")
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
