#!/usr/bin/env bash
# Puts OpenAL Soft's own Windows build in vendor/openal, which plays every
# sound. macOS comes with OpenAL, and Linux has it as a package
# (libopenal1). Without it, everything runs in silence. Run from the
# repository root; safe to run again.
set -euo pipefail

OPENAL_VERSION="1.25.2"
SHA256="67a0c4b800bd860c93c04f38caf8cbe4875f9c84700ac430efc451f70e265434"
DEST="vendor/openal"

case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) ;;
  *) echo "OpenAL comes with $(uname -s) or its packages"; exit 0 ;;
esac

if [ -f "$DEST/.version" ] && [ "$(cat "$DEST/.version")" = "$OPENAL_VERSION" ]; then
  echo "OpenAL Soft $OPENAL_VERSION already in $DEST"
  exit 0
fi

NAME="openal-soft-${OPENAL_VERSION}-bin"
URL="https://github.com/kcat/openal-soft/releases/download/${OPENAL_VERSION}/${NAME}.zip"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "downloading $URL"
curl -fsSL "$URL" -o "$TMP/openal.zip"
echo "$SHA256  $TMP/openal.zip" | sha256sum -c - >/dev/null
# Git for Windows has no unzip, but Windows ships a tar that reads zips.
"$SYSTEMROOT/System32/tar.exe" -xf "$(cygpath -w "$TMP/openal.zip")" -C "$(cygpath -w "$TMP")"
rm -rf "$DEST"
mkdir -p "$DEST/lib"
cp "$TMP/$NAME/bin/Win64/soft_oal.dll" "$DEST/lib/"
cp "$TMP/$NAME/COPYING" "$DEST/LICENSE.openal"
cp "$TMP/$NAME/LICENSE-pffft" "$DEST/LICENSE.pffft"
echo "$OPENAL_VERSION" > "$DEST/.version"
echo "OpenAL Soft $OPENAL_VERSION ready in $DEST"
