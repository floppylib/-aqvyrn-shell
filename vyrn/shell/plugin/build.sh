#!/usr/bin/env bash
# build the VYRN.Blobs and VYRN.Spatial3D QML plugins, install both modules
# onto a QML import path.
#
#   build.sh <qml-import-dir>
#
# drops <qml-import-dir>/VYRN/Blobs/{libvyrn-blobs.so, qmldir, *.qsb, ...} and
# <qml-import-dir>/VYRN/Spatial3D/{libvyrn-spatial3d.so, qmldir, ...}.
# Quickshell picks them up once that dir is on QML2_IMPORT_PATH (vyrn-shell does
# that for the surfaces it supervises). target has no build toolchain, so this
# runs on the dev box (deploy.sh) and the ISO build host (iso/build.sh), never
# on the installed machine. build deps: cmake, ninja, qt6-shadertools,
# qt6-quick3d, a c++20 compiler, Qt6 dev files.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
dest="${1:?usage: build.sh <qml-import-dir>}"
build="${VYRN_BLOBS_BUILD:-$here/build}"

for tool in cmake ninja; do
  command -v "$tool" >/dev/null 2>&1 || {
    advice="$(vyrn-host pkg advice cmake ninja qt6-shadertools qt6-quick3d 2>/dev/null || printf '%s' 'install cmake, ninja, Qt shader tools, and Qt Quick 3D')"
    printf 'build.sh: error: %s is required (%s)\n' "$tool" "$advice" >&2
    exit 1
  }
done

cmake -S "$here" -B "$build" -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build "$build"

# self-contained modules under <build>/qml/VYRN. nuke any prior copy first so a
# renamed / removed file doesn't linger on the import path.
mkdir -p "$dest/VYRN"
for module in Blobs Spatial3D; do
  rm -rf "$dest/VYRN/$module"
  cp -a "$build/qml/VYRN/$module" "$dest/VYRN/$module"
  rm -f "$dest/VYRN/$module"/*.qrc
done
