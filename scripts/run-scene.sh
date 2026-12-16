#!/usr/bin/env bash
# Runs one ww scene headless in CI, saving its last frame to the file given
# after -shot, or `ww run` in a game's directory. Linux draws under a
# virtual display. Hosted macOS runners have no GPU OpenGL can use, so ww
# exits 3 there and the scene is skipped; a scene needing what the GPU
# doesn't offer, as path tracing needs ray queries, exits 4 and is skipped
# too.
set -euo pipefail

# WW names another ww, as a game's directory needs.
ww="${WW:-./fun-out/bin/ww}"
[ -x "$ww.exe" ] && ww="$ww.exe"

status=0
if [ "${RUNNER_OS:-}" = "Linux" ]; then
  xvfb-run -a -s "-screen 0 1280x720x24" "$ww" "$@" || status=$?
else
  "$ww" "$@" || status=$?
fi

if [ "$status" = 3 ] && [ "${RUNNER_OS:-}" = "macOS" ]; then
  echo "::notice::no usable GPU on this runner, '$1' was skipped"
  exit 0
fi
if [ "$status" = 4 ]; then
  echo "::notice::the GPU on this runner lacks what '$1' needs here, it was skipped"
  exit 0
fi
exit "$status"
