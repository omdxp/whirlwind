#!/usr/bin/env bash
# Downloads the pinned wasi-sdk, which `fun build` compiles mods to
# WebAssembly with, into vendor/wasi-sdk. Point WASI_SDK_PATH at it, or at
# any other wasi-sdk. Run from the repository root; safe to run again.
set -euo pipefail

VERSION="35"
DEST="vendor/wasi-sdk"

case "$(uname -s)" in
  Darwin) OS="macos" ;;
  Linux) OS="linux" ;;
  MINGW*|MSYS*|CYGWIN*) OS="windows" ;;
  *) echo "fetch-wasi-sdk: unsupported OS $(uname -s)" >&2; exit 1 ;;
esac
case "$(uname -m)" in
  x86_64|amd64) ARCH="x86_64" ;;
  arm64|aarch64) ARCH="arm64" ;;
  *) echo "fetch-wasi-sdk: unsupported CPU $(uname -m)" >&2; exit 1 ;;
esac

NAME="wasi-sdk-$VERSION.0-$ARCH-$OS"
if [ -f "$DEST/.version" ] && [ "$(cat "$DEST/.version")" = "$NAME" ] &&
  [ -f "$DEST/LICENSE.wasi-sdk" ]; then
  echo "wasi-sdk $VERSION already in $DEST"
  exit 0
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
curl -fsSL --retry 5 --retry-all-errors -o "$TMP/sdk.tar.gz" \
  "https://github.com/WebAssembly/wasi-sdk/releases/download/wasi-sdk-$VERSION/$NAME.tar.gz"
tar -xzf "$TMP/sdk.tar.gz" -C "$TMP"
# The release carries no license of its own, so it comes from the tag.
curl -fsSL --retry 5 --retry-all-errors -o "$TMP/$NAME/LICENSE.wasi-sdk" \
  "https://raw.githubusercontent.com/WebAssembly/wasi-sdk/wasi-sdk-$VERSION/LICENSE"
rm -rf "$DEST"
mkdir -p "$(dirname "$DEST")"
mv "$TMP/$NAME" "$DEST"
echo "$NAME" > "$DEST/.version"
echo "wasi-sdk $VERSION ready in $DEST"
