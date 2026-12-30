#!/usr/bin/env bash
# Puts AMD's own signed build of FidelityFX Super Resolution 3.1 in
# vendor/fsr, which builds the whole picture up from a world drawn smaller.
# AMD ships it for Windows alone; elsewhere, and without it, the engine's
# own upscaling does that. Run from the repository root; safe to run again.
set -euo pipefail

FSR_VERSION="1.1.4"
SHA256="a1624cc4238fef046f30c4d80ce3f47be63fc5f5373f49e3ee9edb9960f54c78"
DEST="vendor/fsr"

case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) ;;
  *) echo "FSR has no build for $(uname -s); the engine's own upscaling is used"; exit 0 ;;
esac

if [ -f "$DEST/.version" ] && [ "$(cat "$DEST/.version")" = "$FSR_VERSION" ]; then
  echo "FidelityFX SDK $FSR_VERSION already in $DEST"
  exit 0
fi

URL="https://raw.githubusercontent.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK/v${FSR_VERSION}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "downloading $URL"
curl -fsSL "$URL/PrebuiltSignedDLL/amd_fidelityfx_vk.dll" -o "$TMP/amd_fidelityfx_vk.dll"
curl -fsSL "$URL/LICENSE.txt" -o "$TMP/LICENSE.fsr"
echo "$SHA256  $TMP/amd_fidelityfx_vk.dll" | sha256sum -c - >/dev/null
rm -rf "$DEST"
mkdir -p "$DEST/lib"
cp "$TMP/amd_fidelityfx_vk.dll" "$DEST/lib/"
cp "$TMP/LICENSE.fsr" "$DEST/"
echo "$FSR_VERSION" > "$DEST/.version"
echo "FidelityFX SDK $FSR_VERSION ready in $DEST"
