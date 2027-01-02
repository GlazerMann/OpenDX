# Compact CodeQL builds for isolated queries

The six resource-intensive C/C++ queries run with the compact native build
profile by default. This requires the configure change that implements
`--without-opengl` and defines `DX_NO_OPENGL`.

The profile uses the executive without X11/Motif or OpenGL. It explicitly
disables HDF4, NetCDF, CDF, TIFF, ImageMagick, JavaDX and the optional native
help GIF decoder. The first six format/Java options were already disabled in
the normal Linux CI script. The profile also skips HTML documentation
installation and builds shared libraries without duplicate installed static
archives. The executive, software rendering, System module and dynamic-module
support remain enabled. Build, Automake checks and installation still run.

The compact profile is restricted to isolated-query workflows. The five
standard C/C++ query shards, Python scan, HDF5 extension scan, native example
and Python extension scan, and ordinary build/test workflows keep their existing
configuration. Query selection and analysis failure handling are unchanged.

Compact results have a separate `/build:compact` SARIF category. The scope of the
six queries is smaller because optional code is absent; a compact result cannot
establish that omitted code passes those queries. To compare with the standard
GUI build, use the respective workflow's **Run workflow** control on main and
select `full_build`. That runs the same query in its original SARIF category.
It may still exceed the runner's resource limits. The compact build is an
attempt to reduce those limits, not a guarantee of successful analysis.

The existing focused audit workflow runs
`tests/audit/test_20270102_codeql_compact_build.py` to check the configuration
and workflow selection with mocked build tools. Actual CodeQL execution verifies
the native build and the resulting database.
