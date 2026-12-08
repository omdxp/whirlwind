#!/usr/bin/env bash
# Puts the pinned GLFW release's static library for this OS in vendor/glfw.
# macOS and Windows download GLFW's own build. Linux has none, so the source
# is built there, which needs cmake, a C compiler and the X11 headers
# (on Debian and Ubuntu: cmake libx11-dev libxrandr-dev libxinerama-dev
# libxcursor-dev libxi-dev). Run from the repository root; safe to run again.
set -euo pipefail

GLFW_VERSION="3.5.1"
DEST="vendor/glfw"

case "$(uname -s)" in
  Darwin)
    ASSET="glfw-${GLFW_VERSION}.bin.MACOS.zip"
    LIB_DIR="lib-universal"
    LIB="libglfw3.a"
    ;;
  MINGW*|MSYS*|CYGWIN*)
    ASSET="glfw-${GLFW_VERSION}.bin.WIN64.zip"
    # Built against the DLL C runtime, as Whirlwind's Windows build is.
    LIB_DIR="lib-vc2022"
    LIB="glfw3.lib"
    ;;
  Linux)
    ASSET="glfw-${GLFW_VERSION}.zip"
    LIB="libglfw3.a"
    ;;
  *) echo "fetch-glfw: unsupported OS $(uname -s)" >&2; exit 1 ;;
esac

if [ -f "$DEST/.version" ] && [ "$(cat "$DEST/.version")" = "$ASSET" ]; then
  echo "GLFW $GLFW_VERSION already in $DEST"
  exit 0
fi

URL="https://github.com/glfw/glfw/releases/download/${GLFW_VERSION}/${ASSET}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "downloading $URL"
curl -fsSL "$URL" -o "$TMP/$ASSET"
mkdir -p "$TMP/x"
if command -v unzip >/dev/null; then
  unzip -q "$TMP/$ASSET" -d "$TMP/x"
else
  # Git for Windows has no unzip, but Windows ships a tar that reads zips.
  "$SYSTEMROOT/System32/tar.exe" -xf "$TMP/$ASSET" -C "$TMP/x"
fi
SRC="$(find "$TMP/x" -mindepth 1 -maxdepth 1 -type d | head -1)"

rm -rf "$DEST"
mkdir -p "$DEST/lib"
if [ "$(uname -s)" = Linux ]; then
  # X11 only for now; GLFW loads the X11 libraries while the program runs,
  # and Wayland desktops run it through XWayland.
  cmake -S "$SRC" -B "$TMP/build" -DCMAKE_BUILD_TYPE=Release \
    -DGLFW_BUILD_EXAMPLES=OFF -DGLFW_BUILD_TESTS=OFF -DGLFW_BUILD_DOCS=OFF \
    -DGLFW_BUILD_WAYLAND=OFF -DGLFW_BUILD_X11=ON >/dev/null
  cmake --build "$TMP/build" --parallel >/dev/null
  cp "$TMP/build/src/$LIB" "$DEST/lib/"
else
  cp "$SRC/$LIB_DIR/$LIB" "$DEST/lib/"
fi
cp "$SRC/LICENSE.md" "$DEST/"
echo "$ASSET" > "$DEST/.version"
echo "GLFW $GLFW_VERSION ready in $DEST"
