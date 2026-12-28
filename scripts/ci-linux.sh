#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
if [[ -z ${DX_PREPARED:-} ]]; then
  sudo apt-get update
  sudo apt-get install -y build-essential gcc g++ autoconf automake libtool flex bison pkg-config libmotif-dev libx11-dev libxt-dev libxext-dev libxmu-dev libxpm-dev libxinerama-dev libxi-dev libsm-dev libice-dev libgl1-mesa-dev libglu1-mesa-dev libjpeg-dev zlib1g-dev
fi
export CC=${CC:-gcc} CXX=${CXX:-g++}
export CFLAGS="-O1 -g -std=gnu11 -fcommon ${CFLAGS:-}"
export CXXFLAGS="-O1 -g -std=gnu++14 ${CXXFLAGS:-}"
x_option=--with-x
if [[ ${DX_HEADLESS:-0} == 1 ]]; then
  x_option=--without-x
fi
autoreconf -fi
./configure --prefix="$RUNNER_TEMP/odx" "$x_option" --without-javadx --without-hdf --without-cdf --without-tiff --without-netcdf --without-magick --disable-dependency-tracking "$@"
if [[ ${DX_HEADLESS:-0} == 1 ]]; then
  grep -q '^#define DX_HEADLESS 1$' include/dxconfig.h
else
  for feature in XM GL GLU; do grep -q "^#define HAVE_LIB$feature 1" include/dxconfig.h; done
fi
# Capture compiler invocations only, not configure, install, or runtime tests.
if [[ ${DX_CAPTURE_COMPILATION:-0} == 1 ]]; then
  bear -- make -j2
else
  make -j2
fi
make check
make install
# Coverage CI runs this in a separate, required step.
if [[ ${DX_DEFER_SMOKE:-0} != 1 ]]; then
  bash scripts/ci-smoke-test.sh "$RUNNER_TEMP/odx/dx"
fi
