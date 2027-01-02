#!/usr/bin/env bash
# Puts the pinned MoltenVK release's library in vendor/moltenvk, which draws
# Vulkan with Metal: macOS has no Vulkan of its own, so games ship this
# beside them. Linux and Windows need none of it. Run from the repository
# root; safe to run again.
set -euo pipefail

MOLTENVK_VERSION="1.4.2"
SHA256="f95765a6229cb7b915990a2890ce12ebe36a730b021545d3d52ae69ce4c4024e"
DEST="vendor/moltenvk"

if [ "$(uname -s)" != "Darwin" ]; then
  echo "MoltenVK is for macOS; $(uname -s) has Vulkan from its drivers"
  exit 0
fi

if [ -f "$DEST/.version" ] && [ "$(cat "$DEST/.version")" = "$MOLTENVK_VERSION" ]; then
  echo "MoltenVK $MOLTENVK_VERSION already in $DEST"
  exit 0
fi

URL="https://github.com/KhronosGroup/MoltenVK/releases/download/v${MOLTENVK_VERSION}/MoltenVK-macos.tar"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "downloading $URL"
curl -fsSL --retry 3 "$URL" -o "$TMP/moltenvk.tar"
echo "$SHA256  $TMP/moltenvk.tar" | shasum -a 256 -c - >/dev/null
tar -xf "$TMP/moltenvk.tar" -C "$TMP"
rm -rf "$DEST"
mkdir -p "$DEST/lib"
cp "$TMP/MoltenVK/MoltenVK/dynamic/dylib/macOS/libMoltenVK.dylib" "$DEST/lib/"
cp "$TMP/MoltenVK/LICENSE" "$DEST/LICENSE.moltenvk"
echo "$MOLTENVK_VERSION" > "$DEST/.version"
echo "MoltenVK $MOLTENVK_VERSION ready in $DEST"
