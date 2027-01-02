#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
# Only isolated, resource-intensive CodeQL queries select this profile.
if [[ ${DX_CODEQL_COMPACT:-0} == 1 ]]; then
  export DX_HEADLESS=1
fi
if [[ -z ${DX_PREPARED:-} ]]; then
  packages=(build-essential gcc g++ autoconf automake libtool flex bison
            pkg-config libjpeg-dev zlib1g-dev)
  if [[ ${DX_CODEQL_COMPACT:-0} != 1 ]]; then
    packages+=(libmotif-dev libx11-dev libxt-dev libxext-dev libxmu-dev
              libxpm-dev libxinerama-dev libxi-dev libsm-dev libice-dev
              libgl1-mesa-dev libglu1-mesa-dev)
  fi
  sudo apt-get update
  sudo apt-get install -y "${packages[@]}"
fi
export CC=${CC:-gcc} CXX=${CXX:-g++}
export CFLAGS="-O1 -g -std=gnu11 -fcommon ${CFLAGS:-}"
export CXXFLAGS="-O1 -g -std=gnu++14 ${CXXFLAGS:-}"
x_option=--with-x
if [[ ${DX_HEADLESS:-0} == 1 ]]; then
  x_option=--without-x
fi
autoreconf -fi
format_options=(--without-javadx --without-hdf --without-cdf --without-tiff
                --without-netcdf --without-magick)
if [[ ${DX_CODEQL_COMPACT:-0} == 1 ]]; then
  # Keep the native executive, software rendering and the System and module
  # loading functionality. Only optional GUI/format code and duplicate
  # static-library compilation are omitted.
  ./configure --prefix="$RUNNER_TEMP/odx" --disable-dependency-tracking "$@" \
    "$x_option" "${format_options[@]}" --without-opengl --without-gif \
    --disable-installhtml --enable-shared --disable-static
  if ! grep -Eq '^#define DX_HEADLESS 1( |$)' include/dxconfig.h; then
    echo "Compact CodeQL build must be headless" >&2
    exit 1
  fi
  # Requires the --without-opengl configure patch. An unrecognized configure
  # option must not silently leave the hardware renderer in the analysis.
  if ! grep -Eq '^#define DX_NO_OPENGL 1( |$)' include/dxconfig.h; then
    echo "Compact CodeQL build requires --without-opengl support" >&2
    exit 1
  fi
  if grep -Eq '^#define (HAVE_LIB(GL|GLU|HCLGLX|HCLGLU|GLWSTATI|XM|DF|CDF|NETCDF|TIFF|MAGICK|GIF)|DX_DISABLE_SYSTEM_MODULE|DX_DISABLE_DYNAMIC_MODULES) 1( |$)' include/dxconfig.h; then
    echo "Unexpected feature configuration in compact CodeQL build" >&2
    exit 1
  fi
else
  ./configure --prefix="$RUNNER_TEMP/odx" "$x_option" "${format_options[@]}" \
    --disable-dependency-tracking "$@"
  if [[ ${DX_HEADLESS:-0} == 1 ]]; then
    grep -q '^#define DX_HEADLESS 1$' include/dxconfig.h
  else
    for feature in XM GL GLU; do grep -q "^#define HAVE_LIB$feature 1" include/dxconfig.h; done
  fi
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
