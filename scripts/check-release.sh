#!/usr/bin/env bash
# Tries what `ww release` zipped into DIR as somebody who downloaded it
# would: each zip unzipped by the system's own tools into a directory with
# nothing of the project's in it; `ww` making a game there, building it,
# playing it and packaging it; every command in its help run in an empty
# folder; and the valley, when it was zipped, drawing itself. Run from the
# repository root.
#
#   check-release.sh DIR           the game is built with this checkout's
#                                  engine, as the version's tag may not
#                                  exist yet, or be at another commit
#   check-release.sh DIR tag       with the engine at the version's tag, as
#                                  the zip of a published release has it
#   check-release.sh DIR tag game  the game alone
set -euo pipefail

dist="$(cd "$1" && pwd)"
engine="${2:-checkout}"
part="${3:-all}"
checkout="$(pwd -W 2> /dev/null || pwd)"
run="$PWD/scripts/run-scene.sh"
repository="https://github.com/omdxp/whirlwind"
temp="$(mktemp -d)"
trap 'rm -rf "$temp"' EXIT

fail() { echo "check-release: $*" >&2; exit 1; }

# A program started from a Mac's desktop may have only 256 files open.
case "$(uname -s)" in
  Darwin|Linux) ulimit -Sn 256 ;;
esac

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
  [ -z "$long" ] || fail "too long to unzip on Windows: $long"
}

# On macOS what's shipped runs from macOS 12 on, and needs nothing that
# only this machine has.
mac_ready() {
  [ "$(uname -s)" = "Darwin" ] || return 0
  find "$1" -type f \( -perm -u+x -o -name '*.dylib' \) | while read -r made; do
    file -b "$made" | grep -q "Mach-O" || continue
    newest="$(otool -l "$made" | awk '
      $1 == "cmd" { old = $2 == "LC_VERSION_MIN_MACOSX" }
      $1 == "minos" || (old && $1 == "version") { print int($2) }' | sort -n | tail -1)"
    [ -n "$newest" ] || fail "$made doesn't say which macOS it needs"
    [ "$newest" -le 12 ] || fail "$made needs macOS $newest"
    echo "$(basename "$made") is for macOS $newest and later"
    # A library names itself there too.
    ! otool -L "$made" | tail -n +2 | grep -vF "/$(basename "$made") " | grep -E "/opt/|/usr/local/" || fail "$made needs a library only this machine has"
  done
  [ -n "$(find "$1" -name libMoltenVK.dylib)" ] || fail "$1 has no MoltenVK"
  echo "ok: $1 is for macOS 12 and later, and needs nothing beside it"
}

for zip in "$dist"/whirlwind-[0-9]*.zip; do
  unpack "$zip"
done
short
mac_ready "$temp/whirlwind"
export WW="$temp/whirlwind/ww"
"$WW" version

# `draws ARGS`: the command draws a picture. It may be skipped for want of a
# GPU, as run-scene.sh says, and for nothing else.
draws() {
  rm -f shot.png
  bash "$run" "$@" -frames 2 -size 320x180 -shot shot.png > said.txt 2>&1 \
    || { cat said.txt; fail "ww $* failed"; }
  if [ -f shot.png ]; then
    "$WW" check picture shot.png > /dev/null || fail "ww $* drew no picture"
  else
    grep -qE "could not (open a window|start \(no window\))" said.txt || { cat said.txt; fail "ww $* drew nothing"; }
    grep "::notice::" said.txt
  fi
  echo "ok: ww $*"
}

# `works ARGS`: the command ends well.
works() {
  "$WW" "$@" > said.txt 2>&1 || { cat said.txt; fail "ww $* failed"; }
  echo "ok: ww $*"
}

# `says TEXT ARGS`: the command can't be done here, and says TEXT.
says() {
  local text="$1"
  shift
  if "$WW" "$@" > said.txt 2>&1; then
    cat said.txt
    fail "ww $* should have said it can't be done here"
  fi
  grep -qF "$text" said.txt || { cat said.txt; fail "ww $* didn't say '$text'"; }
  echo "ok: ww $* says what it needs"
}

# A new game, built, played for a few frames, served and packaged. A
# released `ww` names the engine at its version's tag.
game() {
  cd "$temp"
  works new hop
  cd hop
  grep -q "git = \"$repository\".*tag = \"v" fun.toml || fail "the game doesn't use the released engine"
  if [ "$engine" = "tag" ]; then
    echo "the game is built with $(grep '^whirlwind = ' fun.toml)"
  else
    echo "::notice::the new game is built with this checkout's engine, not the version's tag, which is for a published release"
    sed -i.bak "s|^whirlwind = .*|whirlwind = { path = \"$checkout/src/whirlwind\" }|" fun.toml
    rm fun.toml.bak
  fi
  bash "$run" run -frames 5 -size 320x180 -shot hop.png || fail "the new game doesn't build and run"
  [ -x fun-out/bin/hop ] || [ -x fun-out/bin/hop.exe ] || fail "the new game wasn't built"
  if [ -f hop.png ]; then
    "$WW" check picture hop.png
  fi
  works cook
  works serve -port 4071 -seconds 1
  works package
  ls dist/hop-*.zip > /dev/null
  echo "ok: the released ww makes a game, and it builds, runs and packages"
}

# A command in `ww help`, in an empty folder.
command_here() {
  case "$1" in
    demo|swarm|gl|batch|vk|particles|world|ocean|gi|openworld|physics|edit) draws "$1" ;;
    dense) draws dense -side 4 -rings 32 ;;
    walk)
      draws walk
      draws walk -scene assets/scenes/open.toml
      says "$repository" walk -hot
      says "$repository" walk -scene assets/scenes/city.toml ;;
    netwalk)
      works netwalk -players 2 -frames 60
      draws netwalk -window -bots 1 ;;
    host) draws host -port 4072 ;;
    join) draws join -address 127.0.0.1:4073 ;;
    directory) works directory -port 4074 -seconds 1 ;;
    characters|city) says "$repository" "$1" -frames 2 ;;
    valley) says "scripts/fetch-valley.sh" valley -frames 2 ;;
    release) says "$repository" release ;;
    mods) says "none here" mods ;;
    run|serve|package) says "no fun.toml here" "$1" ;;
    cook) says "the model to read" cook ;;
    # Its check of pictures was tried on those above.
    check) says "can't read it" check picture none.png ;;
    caps)
      bash "$run" caps > /dev/null || fail "ww caps failed"
      echo "ok: ww caps" ;;
    version|help) works "$1" ;;
    # Made above.
    new) ;;
    *) fail "ww $1 is in ww's help, and check-release.sh doesn't try it" ;;
  esac
}

game
if [ "$part" = "game" ]; then
  exit 0
fi

commands="$("$WW" help | tr -d '\r' | sed -n '/^commands:/,/^$/s/^  \([a-z][a-z]*\).*/\1/p')"
[ "$(echo "$commands" | wc -l)" -gt 20 ] || fail "ww help lists no commands"
# A software GPU compiles every shader anew for each of them on one core, so
# CI's Windows runner, the slowest, goes through them in `lanes` at once,
# each in a folder of its own. Anywhere else it's one at a time.
lanes=1
[ "${RUNNER_OS:-}" != "Windows" ] || lanes=4
lane() {
  mkdir "$temp/empty$1"
  cd "$temp/empty$1"
  local i=0
  for name in $commands; do
    [ $((i % lanes)) != "$1" ] || command_here "$name"
    i=$((i + 1))
  done
}
started=""
for k in $(seq 0 $((lanes - 1))); do
  lane "$k" &
  started="$started $!"
done
failed=0
for pid in $started; do
  wait "$pid" || failed=1
done
[ "$failed" = 0 ] || fail "not every command works"

for zip in "$dist"/whirlwind-valley-*.zip; do
  [ -f "$zip" ] || continue
  unpack "$zip"
  short
  mac_ready "$temp/Whirlwind Valley"
  game="$temp/Whirlwind Valley/Whirlwind Valley"
  # Nothing of the player's is read or written.
  (cd "$temp" && APPDATA="$temp" XDG_CONFIG_HOME="$temp" WW="$game" \
    bash "$run" -moment 20 -frames 3 -size 320x180 -shot valley.png)
  "$WW" check picture "$temp/valley.png"
  echo "ok: the released valley draws itself"
done
