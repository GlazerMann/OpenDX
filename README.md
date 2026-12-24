# OpenDX
OpenDX:  Digital Archaeology Revival of IBM’s Open Visualization Data Explorer. A modernized fork bringing classic scientific data visualization to today’s systems

## Building from Git

OpenDX, dxsamples and dxhdf5 share release version 4.7.0.

- [`dxsamples/`](dxsamples/): OpenDX sample networks, data, tutorials,
  and programming examples.
- [`dxhdf5/`](dxhdf5/): HDF5 import modules, documentation, and examples.
- [`py-opendx/`](py-opendx/): optional Python 3 DXLink bindings (version 1.12.0),
  based on Randall Hopper’s 1.11 release. Requires a shared OpenDX build.

All four source trees are available in a single Git checkout; no separate
samples repository or archived dxhdf5 download is required.

The top-level build installs core OpenDX only. To install dxsamples or dxhdf5, first build and install OpenDX, then configure and build each
desired package in its own directory using the same installation prefix.
Building dxhdf5 additionally requires the HDF5 C and C++ development libraries.

See [INSTALL](INSTALL) for the build commands, including an example for a
Linux/HPC installation, and [README](README) for core build prerequisites.
Run `autoreconf -fi` in each package directory when building from Git.
To install without Autotools, use the attached package tarballs on the
[releases page](https://github.com/GlazerMann/OpenDX/releases).

For a batch-only build, pass `--without-x` to `configure`. The build includes
the executive and software rendering to files. It omits the X11/Motif GUI and
GLX rendering. On MSYS2 UCRT64, run the installed
`<prefix>/dx/bin_mingw/dxexec.exe` directly and set `DXROOT` to
`<prefix>/dx` so the executive can find its runtime files.
