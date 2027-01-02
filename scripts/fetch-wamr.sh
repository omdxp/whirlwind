#!/usr/bin/env bash
# Builds the pinned WAMR, the WebAssembly Micro Runtime that runs mods, as
# a shared library in vendor/wamr, with its headers and license. Needs
# git, cmake and a C compiler (MSVC on Windows). Run from the repository
# root; safe to run again.
set -euo pipefail

WAMR_REPO="https://github.com/bytecodealliance/wasm-micro-runtime.git"
WAMR_TAG="WAMR-2.4.6"
DEST="vendor/wamr"

# Made here for macOS 12 and later, as the rest of what a game ships is.
export MACOSX_DEPLOYMENT_TARGET="12.0"

case "$(uname -s)" in
  Darwin) PLATFORM="darwin"; LIB="libiwasm.dylib" ;;
  Linux) PLATFORM="linux"; LIB="libiwasm.so" ;;
  MINGW*|MSYS*|CYGWIN*) PLATFORM="windows"; LIB="libiwasm.dll" ;;
  *) echo "fetch-wamr: unsupported OS $(uname -s)" >&2; exit 1 ;;
esac

# The release and how it's built, so a change to either builds it again.
STAMP="$WAMR_TAG classic-interp wasi software-bounds metered reftypes"
if [ -f "$DEST/.version" ] && [ "$(cat "$DEST/.version")" = "$STAMP" ] &&
  [ -f "$DEST/lib/$LIB" ]; then
  echo "wamr $WAMR_TAG already in $DEST"
  exit 0
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git -c init.defaultBranch=main init -q "$TMP/src"
git -C "$TMP/src" fetch -q --depth 1 "$WAMR_REPO" "refs/tags/$WAMR_TAG"
git -C "$TMP/src" checkout -q FETCH_HEAD

# The classic interpreter with WASI, which mods are built against; no
# ahead-of-time or just-in-time compilers. The fast interpreter counts
# instructions only where the C compiler has computed gotos, which MSVC
# lacks, so the classic one is used everywhere. Memory accesses are checked in
# software rather than by guard pages, so the runtime installs no signal
# handlers of its own and reserves no address space beyond each mod's
# memory. Instructions are counted, so a call that runs too long is
# stopped. Reference types are on, as clang emits them for WebAssembly.
cmake -S "$TMP/src/product-mini/platforms/$PLATFORM" -B "$TMP/build" \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON \
  -DWAMR_BUILD_INTERP=1 -DWAMR_BUILD_FAST_INTERP=0 -DWAMR_BUILD_AOT=0 \
  -DWAMR_BUILD_JIT=0 -DWAMR_BUILD_FAST_JIT=0 -DWAMR_BUILD_LIBC_WASI=1 \
  -DWAMR_BUILD_LIBC_BUILTIN=0 -DWAMR_DISABLE_HW_BOUND_CHECK=1 \
  -DWAMR_BUILD_INSTRUCTION_METERING=1 -DWAMR_BUILD_REF_TYPES=1 >/dev/null
cmake --build "$TMP/build" --config Release --parallel --target vmlib >/dev/null

BUILT="$(find "$TMP/build" -name "$LIB" | head -1)"
if [ -z "$BUILT" ]; then
  echo "fetch-wamr: the build made no $LIB" >&2
  exit 1
fi
rm -rf "$DEST"
mkdir -p "$DEST/lib" "$DEST/include"
# The unversioned name, through any link to the versioned file.
cp -L "$BUILT" "$DEST/lib/$LIB"
cp "$TMP/src/core/iwasm/include/wasm_export.h" "$TMP/src/core/iwasm/include/lib_export.h" "$DEST/include/"
cp "$TMP/src/LICENSE" "$DEST/LICENSE.wamr"
echo "$STAMP" > "$DEST/.version"
echo "wamr $WAMR_TAG ready in $DEST"
