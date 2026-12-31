#!/usr/bin/env bash
# Tries what `ww release` zipped into the directory given as somebody who
# downloaded it would: each zip unzipped by the system's own tools into a
# directory with nothing of the project's in it, `ww` making a game there,
# and the valley, when it was zipped, drawing itself. Run from the
# repository root after building.
set -euo pipefail

dist="$(cd "$1" && pwd)"
ww="$PWD/fun-out/bin/ww"
run="$PWD/scripts/run-scene.sh"
temp="$(mktemp -d)"
trap 'rm -rf "$temp"' EXIT

unpack() {
  if [ -x "${SYSTEMROOT:-}/System32/tar.exe" ]; then
    "$SYSTEMROOT/System32/tar.exe" -xf "$(cygpath -w "$1")" -C "$(cygpath -w "$temp")"
  else
    unzip -q "$1" -d "$temp"
  fi
}

# Windows' own unzip takes no path past 260 letters, and a folder in
# somebody's downloads, named as the zip is, takes a good 100 of them.
short() {
  long="$(cd "$temp" && find . -type f | awk 'length($0) > 142')"
  [ -z "$long" ] || { echo "too long to unzip on Windows: $long"; exit 1; }
}

for zip in "$dist"/whirlwind-[0-9]*.zip; do
  unpack "$zip"
done
short
(cd "$temp" && ./whirlwind/ww version && ./whirlwind/ww new hop && [ -f hop/fun.toml ])
echo "ok: the released ww makes a game"

for zip in "$dist"/whirlwind-valley-*.zip; do
  [ -f "$zip" ] || continue
  unpack "$zip"
  short
  game="$temp/Whirlwind Valley/Whirlwind Valley"
  # Nothing of the player's is read or written.
  (cd "$temp" && APPDATA="$temp" XDG_CONFIG_HOME="$temp" WW="$game" \
    bash "$run" -moment 20 -frames 3 -size 320x180 -shot valley.png)
  "$ww" check picture "$temp/valley.png"
  echo "ok: the released valley draws itself"
done
