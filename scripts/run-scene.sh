#!/usr/bin/env bash
# Runs one ww scene headless in CI, saving its last frame to the file given
# after -shot. Linux draws under a virtual display. Hosted macOS runners have
# no GPU OpenGL can use, so ww exits 3 there and the scene is skipped; so
# does any scene run with WW_SKIP_OK=1 that finds no GPU API it needs.
set -euo pipefail

ww=./fun-out/bin/ww
[ -x "$ww.exe" ] && ww="$ww.exe"

status=0
if [ "${RUNNER_OS:-}" = "Linux" ]; then
  xvfb-run -a -s "-screen 0 1280x720x24" "$ww" "$@" || status=$?
else
  "$ww" "$@" || status=$?
fi

if [ "$status" = 3 ] && { [ "${RUNNER_OS:-}" = "macOS" ] || [ "${WW_SKIP_OK:-}" = 1 ]; }; then
  echo "::notice::no usable GPU on this runner, '$1' was skipped"
  exit 0
fi
exit "$status"
