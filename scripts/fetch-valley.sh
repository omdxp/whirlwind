#!/usr/bin/env bash
# Puts the valley as `ww valley -pack` packs it in fun-out/valley: its
# models, pictures and sounds, too large to keep in the repository, from
# their own release. `ww release -valley fun-out/valley` ships it. Run from
# the repository root; safe to run again.
#
# To change it: `ww valley -pack fun-out/valley`, zip what's in there, put
# the zip on a new release named as TAG is, and name it and its SHA-256
# here.
set -euo pipefail

TAG="assets-valley-4"
SHA256="5cb728a8ba7f6180919aa6a925a2bd5a098c053cf90c90b26e4476cfc2a74b27"
DEST="fun-out/valley"
# Beside it, so it isn't shipped.
HAVE="fun-out/valley.version"

if [ -d "$DEST" ] && [ -f "$HAVE" ] && [ "$(cat "$HAVE")" = "$TAG" ]; then
  echo "the valley's $TAG already in $DEST"
  exit 0
fi

URL="https://github.com/omdxp/whirlwind/releases/download/${TAG}/valley.zip"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "downloading $URL"
curl -fsSL --retry 3 "$URL" -o "$TMP/valley.zip"
if command -v sha256sum >/dev/null; then
  echo "$SHA256  $TMP/valley.zip" | sha256sum -c - >/dev/null
else
  echo "$SHA256  $TMP/valley.zip" | shasum -a 256 -c - >/dev/null
fi
rm -rf "$DEST"
mkdir -p "$DEST"
case "$(uname -s)" in
  # Git for Windows has no unzip, but Windows ships a tar that reads zips.
  MINGW*|MSYS*|CYGWIN*)
    "$SYSTEMROOT/System32/tar.exe" -xf "$(cygpath -w "$TMP/valley.zip")" -C "$(cygpath -w "$DEST")" ;;
  *) unzip -q "$TMP/valley.zip" -d "$DEST" ;;
esac
echo "$TAG" > "$HAVE"
echo "the valley ready in $DEST"
