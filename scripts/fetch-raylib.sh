#!/usr/bin/env bash
# Downloads the pinned raylib release for this OS into vendor/raylib,
# keeping only its static library so the build needs no runtime library
# paths. Run from the repository root; safe to run again.
set -euo pipefail

RAYLIB_VERSION="6.2"
DEST="vendor/raylib"

case "$(uname -s)" in
  Darwin) ASSET="raylib-${RAYLIB_VERSION}_macos.tar.gz" ;;
  Linux)
    case "$(uname -m)" in
      x86_64) ASSET="raylib-${RAYLIB_VERSION}_linux_amd64.tar.gz" ;;
      aarch64|arm64) ASSET="raylib-${RAYLIB_VERSION}_linux_arm64.tar.gz" ;;
      *) echo "fetch-raylib: unsupported Linux architecture $(uname -m)" >&2; exit 1 ;;
    esac
    ;;
  MINGW*|MSYS*|CYGWIN*) ASSET="raylib-${RAYLIB_VERSION}_win64_msvc16.zip" ;;
  *) echo "fetch-raylib: unsupported OS $(uname -s)" >&2; exit 1 ;;
esac

if [ -f "$DEST/.version" ] && [ "$(cat "$DEST/.version")" = "$ASSET" ]; then
  echo "raylib $RAYLIB_VERSION already in $DEST"
  exit 0
fi

URL="https://github.com/raysan5/raylib/releases/download/${RAYLIB_VERSION}/${ASSET}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "downloading $URL"
curl -fsSL "$URL" -o "$TMP/$ASSET"
case "$ASSET" in
  *.zip) unzip -q "$TMP/$ASSET" -d "$TMP/x" ;;
  *) mkdir -p "$TMP/x" && tar -xzf "$TMP/$ASSET" -C "$TMP/x" ;;
esac
SRC="$(find "$TMP/x" -mindepth 1 -maxdepth 1 -type d | head -1)"

rm -rf "$DEST"
mkdir -p "$DEST/include" "$DEST/lib"
cp "$SRC"/include/*.h "$DEST/include/"
# The static library only: libraylib.a, or raylib.lib on Windows.
find "$SRC/lib" -maxdepth 1 \( -name 'libraylib.a' -o -name 'raylib.lib' \) -exec cp {} "$DEST/lib/" \;
echo "$ASSET" > "$DEST/.version"
echo "raylib $RAYLIB_VERSION ready in $DEST"
