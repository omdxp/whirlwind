#!/usr/bin/env bash
# Builds the pinned joltc, the C interface to Jolt Physics, as a shared
# library in vendor/joltc, with its header and licenses. joltc's own build
# fetches the Jolt Physics release it pins. Needs git, cmake and a C++
# compiler (MSVC on Windows). Run from the repository root; safe to run
# again.
set -euo pipefail

JOLTC_REPO="https://github.com/amerkoleci/joltc.git"
# 2026-10-15, which builds Jolt Physics v5.6.0.
JOLTC_REV="2bbcf73b1bec261e0351814662922f1b4784454c"
DEST="vendor/joltc"

# Made here for macOS 12 and later, as the rest of what a game ships is.
export MACOSX_DEPLOYMENT_TARGET="12.0"

case "$(uname -s)" in
  Darwin) LIB="libjoltc.dylib" ;;
  Linux) LIB="libjoltc.so" ;;
  MINGW*|MSYS*|CYGWIN*) LIB="joltc.dll" ;;
  *) echo "fetch-jolt: unsupported OS $(uname -s)" >&2; exit 1 ;;
esac

# The revision and how it's built, so a change to either builds it again.
STAMP="$JOLTC_REV deterministic"
if [ -f "$DEST/.version" ] && [ "$(cat "$DEST/.version")" = "$STAMP" ] &&
  [ -f "$DEST/lib/$LIB" ]; then
  echo "joltc ${JOLTC_REV:0:7} already in $DEST"
  exit 0
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git -c init.defaultBranch=main init -q "$TMP/src"
git -C "$TMP/src" fetch -q --depth 1 "$JOLTC_REPO" "$JOLTC_REV"
git -C "$TMP/src" checkout -q FETCH_HEAD

# Jolt's deterministic flags set both a precise floating-point model and
# no contraction, which Clang reports as one overriding the other.
QUIET=""
if [ "$(uname -s)" = "Darwin" ]; then
  QUIET="-DCMAKE_CXX_FLAGS=-Wno-overriding-option"
fi

# Jolt's GPU compute backends and their shader compilers aren't needed:
# Whirlwind steps physics on the CPU. Built deterministic, with strict
# floating point: the same steps give the same world on every machine,
# and MSVC's fast floating point otherwise drops the sign flips in Jolt's
# quaternion products, turning bodies the wrong way.
cmake -S "$TMP/src" -B "$TMP/build" -DCMAKE_BUILD_TYPE=Release \
  -DJPH_BUILD_SHARED=ON -DJPH_SAMPLES=OFF -DCROSS_PLATFORM_DETERMINISTIC=ON \
  -DJPH_USE_DX12=OFF -DJPH_USE_VK=OFF -DJPH_USE_MTL=OFF $QUIET >/dev/null
cmake --build "$TMP/build" --config Release --parallel --target joltc >/dev/null

BUILT="$(find "$TMP/build" -name "$LIB" -type f | head -1)"
if [ -z "$BUILT" ]; then
  echo "fetch-jolt: the build made no $LIB" >&2
  exit 1
fi
rm -rf "$DEST"
mkdir -p "$DEST/lib" "$DEST/include"
cp "$BUILT" "$DEST/lib/"
cp "$TMP/src/include/joltc.h" "$DEST/include/"
cp "$TMP/src/LICENSE" "$DEST/LICENSE.joltc"
cp "$(find "$TMP/build" -path '*joltphysics-src/LICENSE' | head -1)" "$DEST/LICENSE.jolt"
echo "$STAMP" > "$DEST/.version"
echo "joltc ${JOLTC_REV:0:7} ready in $DEST"
