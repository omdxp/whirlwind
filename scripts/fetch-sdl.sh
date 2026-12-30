#!/usr/bin/env bash
# Puts the pinned SDL release's shared library for this OS in vendor/sdl,
# for game controllers: their rumble, triggers and lights. Without it they
# still play, through GLFW, and shake nothing.
# macOS and Windows download SDL's own build. Linux has none, so the source
# is built there with only what controllers need, which takes cmake and a C
# compiler. Run from the repository root; safe to run again.
set -euo pipefail

SDL_VERSION="3.4.22"
DEST="vendor/sdl"

case "$(uname -s)" in
  Darwin) ASSET="SDL3-${SDL_VERSION}.dmg" ;;
  MINGW*|MSYS*|CYGWIN*) ASSET="SDL3-${SDL_VERSION}-win32-x64.zip" ;;
  Linux) ASSET="SDL3-${SDL_VERSION}.tar.gz" ;;
  *) echo "fetch-sdl: unsupported OS $(uname -s)" >&2; exit 1 ;;
esac

if [ -f "$DEST/.version" ] && [ "$(cat "$DEST/.version")" = "$ASSET" ]; then
  echo "SDL $SDL_VERSION already in $DEST"
  exit 0
fi

URL="https://github.com/libsdl-org/SDL/releases/download/release-${SDL_VERSION}/${ASSET}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "downloading $URL"
curl -fsSL "$URL" -o "$TMP/$ASSET"
rm -rf "$DEST"
mkdir -p "$DEST/lib" "$TMP/x"

case "$ASSET" in
  *.dmg)
    hdiutil attach -quiet -nobrowse -readonly -mountpoint "$TMP/x" "$TMP/$ASSET"
    FRAMEWORK="$(find "$TMP/x" -type d -path '*macos*' -name SDL3.framework | head -1)"
    cp -L "$FRAMEWORK/SDL3" "$DEST/lib/libSDL3.0.dylib"
    hdiutil detach -quiet "$TMP/x"
    ;;
  *.zip)
    if command -v unzip >/dev/null; then
      unzip -q "$TMP/$ASSET" -d "$TMP/x"
    else
      # Git for Windows has no unzip, but Windows ships a tar that reads zips.
      "$SYSTEMROOT/System32/tar.exe" -xf "$TMP/$ASSET" -C "$TMP/x"
    fi
    cp "$TMP/x/SDL3.dll" "$DEST/lib/"
    ;;
  *)
    tar -xzf "$TMP/$ASSET" -C "$TMP/x"
    SRC="$TMP/x/SDL3-${SDL_VERSION}"
    OFF=()
    for part in VIDEO RENDER GPU AUDIO CAMERA DIALOG TRAY NOTIFICATION; do
      OFF+=("-DSDL_$part=OFF")
    done
    cmake -S "$SRC" -B "$TMP/build" -DCMAKE_BUILD_TYPE=Release -DSDL_SHARED=ON \
      -DSDL_STATIC=OFF -DSDL_TEST_LIBRARY=OFF -DSDL_UNIX_CONSOLE_BUILD=ON "${OFF[@]}" >/dev/null
    cmake --build "$TMP/build" --parallel >/dev/null
    cp -L "$TMP/build/libSDL3.so.0" "$DEST/lib/libSDL3.so"
    ;;
esac
# The licence, from the release's own source.
curl -fsSL "https://raw.githubusercontent.com/libsdl-org/SDL/release-${SDL_VERSION}/LICENSE.txt" \
  -o "$DEST/LICENSE.sdl"
echo "$ASSET" > "$DEST/.version"
echo "SDL $SDL_VERSION ready in $DEST"
