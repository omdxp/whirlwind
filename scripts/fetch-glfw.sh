#!/usr/bin/env bash
# Downloads the pinned GLFW release's static library for this OS into
# vendor/glfw. Linux uses the system's GLFW instead, from its package
# manager (libglfw3-dev on Debian and Ubuntu), so there is nothing to fetch
# there. Run from the repository root; safe to run again.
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
    echo "fetch-glfw: Linux uses the system GLFW (install libglfw3-dev)"
    exit 0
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
unzip -q "$TMP/$ASSET" -d "$TMP/x"
SRC="$(find "$TMP/x" -mindepth 1 -maxdepth 1 -type d | head -1)"

rm -rf "$DEST"
mkdir -p "$DEST/lib"
cp "$SRC/$LIB_DIR/$LIB" "$DEST/lib/"
cp "$SRC/LICENSE.md" "$DEST/"
echo "$ASSET" > "$DEST/.version"
echo "GLFW $GLFW_VERSION ready in $DEST"
