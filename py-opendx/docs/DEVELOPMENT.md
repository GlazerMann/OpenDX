# Building the bindings

Follow INSTALL and activate the virtual environment. Run
`python3 -m pip install build` and `python3 -m build py-opendx` from the repository
root. This builds a source archive and a wheel from that archive. Test the wheel
from outside the source directory in a fresh environment.

Edit DX/DXL.i and the Python facade. The build regenerates the C wrapper from
the installed dxl.h in the build directory using SWIG 4 with -python -noproxy.
Keep generated C and temporary binaries out of Git. Reinstall the core after
changing DXLink, and use a clean package build directory when switching prefixes.
