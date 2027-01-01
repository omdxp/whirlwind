#!/usr/bin/env bash
# Checks Whirlwind end to end, as CI does after building and testing it.
# A few scenes, each covering many systems, drawn small on this GPU's
# fast paths, again with every fallback forced, and path traced where
# rays are traced: frames of one view drawn different ways must agree
# (`ww check same`), every frame must be a picture (`ww check picture`).
# Then a game is walked with mods, edited, made with a mod, packaged,
# served and joined, and players walk together over a bad network, on
# streamed ground and in a city shared by a server for each region.
# Given none of `scenes`, `systems` and `games` it checks all three, and
# otherwise those named, for runners whose software GPU is slow to share
# them out: the scenes drawn; what the GPU offers, the city and recording;
# and the games played, made and served. Run from the repository root after
# building, cooking the lantern and the scan, fetching the sample models and
# wasi-sdk, with WASI_SDK_PATH pointing at it, and building WAMR.
set -euo pipefail

parts="${*:-scenes systems games}"
asked() { [[ " $parts " == *" $1 "* ]]; }
for part in $parts; do
  case "$part" in
    scenes|systems|games) ;;
    *) echo "check.sh: no part called $part; there are scenes, systems and games" >&2; exit 2 ;;
  esac
done

ww="./fun-out/bin/ww"
[ -x "$ww.exe" ] && ww="$ww.exe"
# The frames drawn, none left from the last run.
frames=fun-out/frames
rm -rf $frames
mkdir -p $frames
scene() { bash scripts/run-scene.sh "$@" -size 320x180 -no-hud; }
fallbacks="-paths draw-count=fallback,visibility-buffer=fallback,compute-raster=fallback,ray-query=fallback,mesh-shaders=fallback,packed-textures=fallback"

# What a log says without its colours, for looking things up in it.
plain() { sed $'s/\x1b\\[[0-9;]*m//g' "$1"; }

# `same A B WITHIN`: A and B agree within WITHIN, skipped with a notice
# when a scene was skipped because the GPU lacks what it needs.
same() {
  if [ ! -f "$1" ] || [ ! -f "$2" ]; then
    echo "::notice::$1 and $2 weren't both drawn here, not compared"
    return 0
  fi
  "$ww" check same "$1" "$2" -within "$3"
}

if asked scenes || asked systems; then
# What the GPU offers past the baseline and the path each feature takes;
# then the 2D scenes, on OpenGL and Vulkan.
bash scripts/run-scene.sh caps
bash scripts/run-scene.sh demo -frames 10 -shot $frames/demo.png
bash scripts/run-scene.sh swarm -gpu vulkan -count 10000 -zoom 0.19 -frames 20 -shot $frames/swarm.png
bash scripts/run-scene.sh particles -count 200000 -frames 20 -shot $frames/particles.png

if ! asked scenes; then
  scene city -still -frames 8 -cars 2000 -people 4000 -shot $frames/city.png
fi
fi

if asked scenes; then
# The world: the cooked lantern at golden hour under cloud and rain, a
# scanned boulder before it drawn through virtualized geometry, a river
# through it, 300 point lights, through an 85 mm lens at f/1.8.
world="-model fun-out/lantern.wwm -scan assets/models/coast-rocks/coast_rocks_05.gltf -time 19.3 -clouds 0.7 -rain 0.7 -river -lights 300 -aperture 1.8 -shutter 0.0002 -focus 10 -focal 85"
scene world $world -still -frames 16 -shot $frames/world.png
scene world $world -still -frames 16 $fallbacks -shot $frames/world-fallback.png
scene world $world -reference -frames 32 -shot $frames/world-reference.png

# The city: textured streets and buildings streamed in cells, parks and
# trees, cars and people held still, lit by traced light or the probes
# and reflection probes.
scene city -still -frames 16 -cars 2000 -people 4000 -shot $frames/city.png
scene city -still -frames 16 -cars 2000 -people 4000 $fallbacks -shot $frames/city-fallback.png
scene city -still -cars 2000 -people 4000 -reference -frames 256 -shot $frames/city-reference.png

# A room lit by bounced light through fog, its probes traced or drawn as
# cube faces.
scene gi -fog -frames 60 -shot $frames/gi.png
scene gi -fog -frames 60 $fallbacks -shot $frames/gi-fallback.png
scene gi -fog -reference -frames 32 -shot $frames/gi-reference.png

# Virtual geometry streamed within a 1 MB budget, given frames enough for
# its pages to arrive, then the sea, then skin, hair, eyes, cloth and a
# face held at two moments of its performance.
dense="-side 12 -rings 96 -budget 1 -cooked fun-out/boulder.wwv -frames 32"
scene dense $dense -shot $frames/dense.png
scene dense $dense $fallbacks -shot $frames/dense-fallback.png
scene ocean -still -frames 8 -shot $frames/ocean.png
scene ocean -still -reference -frames 16 -shot $frames/ocean-reference.png
scene characters -strands 6000 -moment 11 -frames 4 -shot $frames/characters.png
scene characters -strands 6000 -moment 4.5 -frames 4 -shot $frames/characters-smile.png
scene characters -strands 6000 -moment 11 -reference -frames 16 -shot $frames/characters-reference.png

# Streamed ground walked on through the physics world.
scene openworld -walk -cooked fun-out/boulder.wwv -speed 60 -frames 60 -shot $frames/openworld.png
fi

if asked systems; then
# The world recorded: numbered pictures, the last of them what a frame
# saved at the same moment is; then a GIF, which starts by saying it is one.
# Wide enough for a window with a title bar, which Windows won't have
# narrower than some 350 across.
rm -rf fun-out/recorded
bash scripts/run-scene.sh world -still -frames 16 -size 480x270 -no-hud -shot fun-out/recorded-shot.png
bash scripts/run-scene.sh world -still -frames 16 -size 480x270 -no-hud -record fun-out/recorded/world.png
if [ -f fun-out/recorded-shot.png ]; then
  "$ww" check same fun-out/recorded-shot.png fun-out/recorded/world-00016.png -within 0.01
fi
bash scripts/run-scene.sh demo -frames 10 -record fun-out/recorded/demo.gif
if [ -d fun-out/recorded ] && [ -f $frames/demo.png ]; then
  head -c 6 fun-out/recorded/demo.gif | grep -q GIF89a
fi
fi

if asked scenes || asked systems; then
"$ww" check picture $frames/*.png
fi

if asked scenes; then
# Fast paths against fallbacks: shadow maps for traced shadows, the index
# expansion for the visibility buffer and mesh shaders, probes drawn as
# cube faces for traced ones, reflection probes and what was on screen for
# traced reflections.
same $frames/world.png $frames/world-fallback.png 0.03
same $frames/city.png $frames/city-fallback.png 0.16
same $frames/gi.png $frames/gi-fallback.png 0.08
same $frames/dense.png $frames/dense-fallback.png 0.01
# Drawn frames against the path-traced reference.
same $frames/world.png $frames/world-reference.png 0.1
same $frames/city.png $frames/city-reference.png 0.1
same $frames/gi.png $frames/gi-reference.png 0.1
same $frames/ocean.png $frames/ocean-reference.png 0.1
same $frames/characters.png $frames/characters-reference.png 0.05
# And different pictures told apart: the world from the city, and the
# face open-mouthed from the face smiling.
if [ -f $frames/world.png ] && "$ww" check same $frames/world.png $frames/city.png -within 0.1 > /dev/null; then
  echo "the world and the city passed for the same picture"
  exit 1
fi
if [ -f $frames/characters.png ] && "$ww" check same $frames/characters.png $frames/characters-smile.png -within 0.0001 > /dev/null; then
  echo "the face looked the same at two moments of its performance"
  exit 1
fi
fi

if ! asked games; then
  exit 0
fi

# The city played, profiled as it goes, with the sample mods built to
# WebAssembly playing along: the player gets into the car at the kerb and
# drives it off, holding to the road, the profile is written as a trace,
# the beacon is heard, and the rogue is kept from the scene's file and
# stopped for looping forever while the game drives on.
"$ww" mods
scene walk -scene assets/scenes/city.toml -drive -mods fun-out/mods -frames 90 -profile -trace fun-out/walk-trace.json -shot $frames/walk.png | tee fun-out/walk-log.txt
plain fun-out/walk-log.txt > fun-out/walk.txt
if grep -q "ended at" fun-out/walk.txt; then
  grep -q "lit at .* mod=beacon" fun-out/walk.txt
  grep -q "can't read the scene mod=rogue" fun-out/walk.txt
  grep -q "stopped: .*instruction limit exceeded mod=rogue" fun-out/walk.txt
  grep "ended at" fun-out/walk.txt | sed 's/.*ended at ([^,]*, \([^,]*\),.*/\1/' | awk '{ exit !($1 > -0.1) }'
  grep "drove" fun-out/walk.txt | sed 's/.*drove \([0-9.]*\) m.*/\1/' | awk '{ exit !($1 > 1) }'
  head -c 40 fun-out/walk-trace.json | grep -q traceEvents
  grep -q '"name":"physics"' fun-out/walk-trace.json
fi

# The editor on the city, a tower edited by hand selected.
scene edit -scene assets/scenes/city.toml -select lot:30,20 -frames 8 -shot $frames/edit.png

# A new game made as docs/tutorial.md makes it, its code the tutorial's,
# packaged, unzipped somewhere else by the system's own tools, its
# dedicated server run from the package and joined by the game from a
# directory with nothing of the project's in it. Hosted macOS
# runners can't open the game's window, so there only the server is
# checked.
root="$PWD"
temp="${RUNNER_TEMP:-$root/fun-out}"
rm -rf fun-out/hop "$temp/dist" "$temp/shipped"
"$ww" new hop -in fun-out
"$ww" check tutorial docs/tutorial.md fun-out/hop
# With the beacon as the game's own mod, built and shipped beside it.
mkdir -p fun-out/hop/mods
cp -r mods/beacon fun-out/hop/mods/
rm -rf fun-out/hop/mods/beacon/fun-out fun-out/hop/mods/beacon/fun.lock
sed -i.bak "s|\.\./\.\./modapi|$(pwd -W 2> /dev/null || pwd)/modapi|" fun-out/hop/mods/beacon/fun.toml
(cd fun-out/hop && "$root/$ww" package -out "$temp/dist")
mkdir -p "$temp/shipped/elsewhere"
cd "$temp/shipped"
zip=$(ls ../dist/hop-*.zip)
# Windows' own tar reads zips; Git Bash's tar doesn't.
if [ -x /c/Windows/System32/tar.exe ]; then
  /c/Windows/System32/tar.exe -xf "$zip"
else
  unzip -q "$zip"
fi
exe="$PWD/hop/hop"
srv="$PWD/hop/hop_server"
[ -f "$exe.exe" ] && exe="$exe.exe" && srv="$srv.exe"
"$srv" -port 4071 -seconds 600 > server.log 2>&1 &
server=$!
# Stopped however the check ends, or it would hold its folder and port.
trap 'kill "$server" 2> /dev/null || true' EXIT
for i in $(seq 1 60); do grep -q "serving" server.log && break; sleep 1; done
grep -q "serving" server.log
if [ "${RUNNER_OS:-}" != "macOS" ]; then
  cd elsewhere
  WW="$exe" bash "$root/scripts/run-scene.sh" -join 127.0.0.1:4071 -frames 60 -size 320x180 -shot "$root/$frames/hop.png" | tee ../game.log
  cd ..
  plain server.log | grep "players joined=1" > /dev/null
  plain game.log | grep "lit at .* mod=beacon" > /dev/null
  "$root/$ww" check picture "$root/$frames/hop.png" "$root/$frames/walk.png" "$root/$frames/edit.png"
fi
kill "$server" 2> /dev/null || true
cat server.log
cd "$root"

# Four players walking streamed ground a kilometre and more apart through a
# server, over a simulated 150 ms round trip losing 2% of packets; exits
# nonzero unless every client agrees on where every crate ends up.
"$ww" netwalk -players 4 -frames 600 -latency 0.075 -loss 0.02 -scene assets/scenes/open.toml

# Four players in a city cut into four regions, each region's server in a
# physics world of its own, the first driving the parked car off down the
# avenue: players, crates, cars and people handed across the lines between
# them. Exits nonzero unless players and the driven car were handed over
# and every client agrees with the servers on the crates and the city.
"$ww" netwalk -players 4 -frames 900 -latency 0.075 -loss 0.02 -drive -scene assets/scenes/city.toml
