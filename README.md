# OpenDX
OpenDX:  Digital Archaeology Revival of IBM’s Open Visualization Data Explorer. A modernized fork bringing classic scientific data visualization to today’s systems

## Building from Git

This repository contains OpenDX 4.5.2 and two optional companion packages:

- [`dxsamples-4.4.0/`](dxsamples-4.4.0/): OpenDX sample networks, data, tutorials,
  and programming examples (version 4.4.0).
- [`dxhdf5/`](dxhdf5/): HDF5 import modules, documentation, and examples
  (version 0.4.5).

All three source trees are available in a single Git checkout; no separate
samples repository or archived dxhdf5 download is required.

The top-level build installs core OpenDX only. To install the companion
packages, first build and install OpenDX, then configure and build each
desired package in its own directory using the same installation prefix.
Building dxhdf5 additionally requires the HDF5 C and C++ development libraries.

See [INSTALL](INSTALL) for the build commands, including an example for a
Linux/HPC installation, and [README](README) for core build prerequisites.
