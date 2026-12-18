#!/usr/bin/env bash
# Draws the 3D scenes and checks what they drew: each the way this GPU's
# fast paths draw it, again with the fallbacks forced, and, where rays are
# traced, path traced as a reference. Frames of one view drawn different
# ways must agree (`ww check same`), and every frame must be a picture
# (`ww check picture`). Drawn small and without the corner panel, so
# software Vulkan gets through them quickly. Run from the repository root,
# after building, cooking the lantern and the boulder, and fetching the
# sample models; CI runs it on every system.
set -euo pipefail

scene() { bash scripts/run-scene.sh "$@" -size 640x360 -no-hud; }
ww="./fun-out/bin/ww"
[ -x "$ww.exe" ] && ww="$ww.exe"
fallback="-paths ray-query=fallback"

# `same A B WITHIN`: A and B agree within WITHIN, skipped with a notice
# when a scene was skipped because the GPU lacks what it needs.
same() {
  if [ ! -f "$1" ] || [ ! -f "$2" ]; then
    echo "::notice::$1 and $2 weren't both drawn here, not compared"
    return 0
  fi
  "$ww" check same "$1" "$2" -within "$3"
}

# The world: the lantern at golden hour, and at noon to tell the check can
# tell them apart; under clouds; at dusk by 300 point lights; on polished
# steel. Each from a still camera, the fast paths and the fallbacks.
scene world -model fun-out/lantern.wwm -time 19.3 -still -frames 32 -shot world.png
scene world -model fun-out/lantern.wwm -time 19.3 -still -frames 32 $fallback -shot world-fallback.png
scene world -model fun-out/lantern.wwm -time 13 -still -frames 32 -shot noon.png
scene world -time 15 -clouds 0.45 -still -frames 32 -shot clouds.png
scene world -time 15 -clouds 0.45 -still -frames 32 $fallback -shot clouds-fallback.png
scene world -time 19.3 -clouds 0.95 -still -frames 32 -shot overcast.png
scene world -lights 300 -still -frames 32 -shot lights.png
scene world -lights 300 -still -frames 32 $fallback -shot lights-fallback.png
scene world -time 15 -clouds 0.9 -rain 0.8 -river -still -frames 32 -shot rain.png
scene world -time 15 -clouds 0.9 -rain 0.8 -river -still -frames 32 $fallback -shot rain-fallback.png
lens="-model fun-out/lantern.wwm -time 15 -aperture 1.8 -shutter 0.0002 -focus 10 -focal 85"
scene world $lens -still -frames 32 -shot camera.png
scene world -polished -time 15 -still -frames 32 -shot polished.png
scene world -polished -time 15 -still -frames 32 $fallback -shot polished-fallback.png

# Virtual geometry, its pages streamed within a 1 MB budget: the fast
# paths, the index expansion every other GPU uses, and shadow maps.
dense_args="-side 12 -rings 96 -budget 1 -cooked fun-out/boulder.wwv -frames 32"
scene dense $dense_args -shot dense.png
scene dense $dense_args -paths visibility-buffer=fallback,mesh-shaders=fallback -shot dense-expanded.png
scene dense $dense_args $fallback -shot dense-fallback.png

# The room lit by bounced light, clear and in fog, its probes traced and
# drawn as cube faces.
scene gi -frames 120 -shot gi.png
scene gi -frames 120 $fallback -shot gi-fallback.png
scene gi -fog -frames 120 -shot gi-fog.png
scene gi -fog -frames 120 $fallback -shot gi-fog-fallback.png

# The sea under a 10 m/s wind, held still, and under a 16 m/s wind at
# sunset, moving, with whitecaps.
scene ocean -still -frames 16 -shot ocean.png
scene ocean -still -frames 16 $fallback -shot ocean-fallback.png
scene ocean -wind 16 -time 18.5 -clouds 0.5 -frames 24 -shot ocean-storm.png

# A scanned head as skin, hair over it, eyes and cloth: few frames, as
# its hair is millions of triangles for software Vulkan to draw.
scene characters -frames 8 -shot characters.png

# A city grown from a seed at golden hour, its street lit by what bounces
# between the buildings, cells round the camera loaded in full.
scene city -still -frames 64 -shot city.png
scene city -still -frames 64 $fallback -shot city-fallback.png

# Streamed ground flown over fast, so cells load and free; and walked.
scene openworld -cooked fun-out/boulder.wwv -speed 600 -frames 32 -shot openworld.png
scene openworld -cooked fun-out/boulder.wwv -speed 600 -frames 32 $fallback -shot openworld-fallback.png
scene openworld -walk -cooked fun-out/boulder.wwv -speed 60 -frames 90 -shot openworld-walk.png

# The path-traced reference of the world, the polished floor and the
# room, where rays are traced; skipped elsewhere.
scene world -model fun-out/lantern.wwm -time 19.3 -reference -frames 32 -shot world-reference.png
scene world -polished -time 15 -reference -frames 32 -shot polished-reference.png
scene gi -reference -frames 64 -shot gi-reference.png
scene gi -fog -reference -frames 64 -shot gi-fog-reference.png
scene ocean -still -reference -frames 24 -shot ocean-reference.png
scene world $lens -reference -frames 32 -shot camera-reference.png
scene world -time 15 -clouds 0.9 -rain 0.8 -river -reference -frames 32 -shot rain-reference.png
scene characters -reference -frames 32 -shot characters-reference.png
scene city -still -reference -frames 256 -shot city-reference.png

"$ww" check picture *.png

# The fast paths and the fallbacks draw the same picture: shadow maps
# against traced shadows, the index expansion against the visibility
# buffer and mesh shaders; probes drawn as cube faces gather a little
# differently from traced ones. Polished steel isn't compared, its
# fallback reflecting only the sky. The world's rough ground reflects
# what's round it where rays are traced, the sky's estimate elsewhere.
same world.png world-fallback.png 0.02
same clouds.png clouds-fallback.png 0.01
same lights.png lights-fallback.png 0.01
same dense.png dense-expanded.png 0.01
same dense.png dense-fallback.png 0.01
same openworld.png openworld-fallback.png 0.01
same ocean.png ocean-fallback.png 0.02
# Puddles and the river reflect what stands in them where rays are traced,
# only the sky elsewhere.
same rain.png rain-fallback.png 0.05
same gi.png gi-fallback.png 0.08
same gi-fog.png gi-fog-fallback.png 0.08
# The street's light traced a ray a pixel against the probes', and its
# reflections traced against what was on screen and the reflection
# probes down each street.
same city.png city-fallback.png 0.16

# The drawn frames against the path-traced reference: the raster paths'
# light where it should be. Golden hour against noon is the check telling
# two different pictures apart.
same world.png world-reference.png 0.1
same polished.png polished-reference.png 0.1
same gi.png gi-reference.png 0.1
same gi-fog.png gi-fog-reference.png 0.1
same ocean.png ocean-reference.png 0.1
# An 85 mm lens at f/1.8 focused at 10 m: depth of field drawn by the
# camera pass against the path tracer's thin lens.
same camera.png camera-reference.png 0.05
# Skin, hair, eyes and cloth, each shaded the same way by both, skin's
# light bled through its surface where it's drawn and walked under it
# where it's traced.
same characters.png characters-reference.png 0.05
# The city at golden hour, lit mostly by what bounces between its
# buildings.
same city.png city-reference.png 0.1
same rain.png rain-reference.png 0.1
if "$ww" check same world.png noon.png -within 0.1 > /dev/null; then
  echo "golden hour and noon passed for the same picture"
  exit 1
fi
