# OpenDX

OpenDX (Open Visualization Data Explorer) is a scientific visualization
and data analysis system originally developed at IBM Research. This Digital
Archaeology revival modernizes the classic C and C++ codebase for current
systems while preserving its visual programming environment.

## What OpenDX can do

- Visualize experimental measurements and simulation results, including scalar,
  vector and tensor fields on regular or irregular meshes.
- Extract slices, contours and isosurfaces; render volumes and surfaces;
  and represent vector fields using arrows, streamlines and ribbons.
- Map values to color or grayscale, or use the RubberSheet module to encode
  scalar values as surface displacement.
- Explore images with interactive camera controls, change visualization
  parameters and create animations.

## How OpenDX works

A visualization is assembled as a reusable dataflow network: import data,
transform it with processing modules and render or export the result.

- The common field data model separates sample positions, mesh connections
  (when present) and data values, which may be associated with points or
  cells.
- The Data Browser and Data Prompter help inspect and import datasets.
- The Visual Program Editor (VPE) provides a graphical interface for
  connecting modules. Networks are saved as scripts (typically `.net`
  files) and the same language can be executed without the GUI.
- The Image window and control panels provide interactive visualization.
  Data-driven interactors, such as sliders and vector controls, can adapt
  their ranges to the input.
- The Module Builder and programming interfaces support the development of
  custom visualization modules.

The graphical interface uses X11 and Motif. It communicates with a separate
executive process that evaluates the network, can schedule independent
operations in parallel and can reuse cached intermediate results when
parameters change. The software renderer supports irregular-grid volume
rendering and combined surface and volume representations.

## Running trusted workloads

OpenDX networks and custom modules are executable workloads, not passive
visualization data. Run only networks and modules from trusted sources. Use
an unprivileged account and keep runtime binaries, libraries and module search
locations under the control of the account administrator. On shared systems,
run each workload under its own identity or in an isolated execution environment
with only the necessary files, credentials and network access. Do not expose the
executive directly to untrusted clients. Disabling one execution feature does
not make OpenDX a sandbox for arbitrary networks.

## Examples and documentation

The [sample gallery](dxsamples/GALLERY.md) shows bundled historical previews
and links to runnable sample networks, including terrain imagery, flow
visualization, MRI slices, isosurfaces and volume rendering.

The original manuals are included in the source tree in HTML format. Open
them locally in a browser after checkout:

- [QuickStart Guide](html/qikguide.htm)
- [User's Guide](html/usrguide.htm)
- [User's Reference (module reference)](html/refguide.htm)
- [Programmer's Reference](html/proguide.htm)

## History

IBM introduced Visualization Data Explorer in 1991 and published a
description of its architecture at IEEE Visualization in 1992. IBM made
the source code available in 1999; Greg Abram, from the original IBM team,
initially led the open-source project. See [AUTHORS](AUTHORS) for credits
and [NEWS](NEWS) and [ChangeLog](ChangeLog) for release history.

This repository continues development of the historic OpenDX software.
The original opendx.org website is outdated; use this repository's
[releases](https://github.com/GlazerMann/OpenDX/releases) and
[issue tracker](https://github.com/GlazerMann/OpenDX/issues) for this revival.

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

To keep the X11/Motif GUI but omit OpenGL and GLU, configure with
`--with-x --without-opengl`. OpenDX uses its built-in software renderer
(including X11 image display); hardware rendering is disabled. OpenGL
development headers and libraries are not required. X11 and Motif
development dependencies are still required. The default GUI build
continues to include OpenGL hardware rendering.

For a batch-only build, pass `--without-x` to `configure`. The build includes
the executive and software rendering to files. It omits the X11/Motif GUI and
GLX rendering. On MSYS2 UCRT64, run the installed
`<prefix>/dx/bin_mingw/dxexec.exe` directly and set `DXROOT` to
`<prefix>/dx` so the executive can find its runtime files.

Windows support in this revival is experimental and batch-only; the
historical desktop GUI is not claimed to work in that build.

## Related projects and research

- [GridDataFormats](https://www.mdanalysis.org/GridDataFormats/gridData/formats.html)
  provides Python readers and writers for a subset of the OpenDX file format,
  including regular grids. It is distinct from the bundled DXLink bindings.
- [Original Py-OpenDX project](https://people.freebsd.org/~rhh/py-opendx/):
  historical background for the modern bindings in [py-opendx/](py-opendx/).
- [Spack recipe](https://github.com/spack/spack-packages/blob/develop/repos/spack_repo/builtin/packages/opendx/package.py):
  external packaging for OpenDX. At the time of writing, this recipe
  targets the older Mwoolsey/OpenDX fork rather than this revival.

Published applications and technical references include:

- Lucas et al. (1992), [An architecture for a scientific visualization
  system](https://doi.org/10.1109/VISUAL.1992.235219).
- [A scientific visualization renderer](https://research.ibm.com/publications/a-scientific-visualization-renderer)
  (1992): IBM's description of the Data Explorer rendering architecture.
- Heber et al. (2005), [Supporting Finite Element Analysis with a Relational
  Database Backend, Part III](https://www.microsoft.com/en-us/research/publication/supporting-finite-element-analysis-with-a-relational-database-backend-part-iii-opendx-where-the-numbers-come-alive/):
  visualizing metallic polycrystal simulations with OpenDX and SQL Server.
- [Visualizing Meta-Features in Proteomic Maps](https://pmc.ncbi.nlm.nih.gov/articles/PMC3176264/)
  (2011): describes an earlier OpenDX-based prototype for proteomics.
- Hagon (2004), [LaTeX in 3D: OpenDX
  annotations](https://www.tug.org/tugboat/tb25-2/tb81hagon.pdf):
  describes the external DXfontutils system for mathematical labels.

For additional historical learning resources, see Mike Bailey's
[OpenDX teaching materials](https://web.engr.oregonstate.edu/~mjb/opendx/),
which also reference the book *OpenDX: Paths to Visualization* by David
Thompson, Jeff Braun and Ray Ford.

See also [IBM OpenDX on Wikipedia](https://en.wikipedia.org/wiki/IBM_OpenDX)
for historical background.

## License

The original OpenDX code is distributed under the
[IBM Public License - OpenDX Version 1.0](LICENSE).
See [LICENSE.md](LICENSE.md) and the individual component notices for the
licensing of modern contributions and bundled third-party code.
