# A tour of the scenes

Each part of the engine has a `ww` command that shows it working. `ww
help` lists them all with their options. Every scene takes:

- `-frames N` to stop after N frames, and `-shot FILE` to save the last
  one as a PNG, which is how CI runs them;
- `-uncapped` to turn vsync off, so the closing line reports the real
  average frame rate;
- `-size 2560x1440` to open the window at that size in place of its own,
  to measure at the resolution a game would run at;
- `-paths` to force the path a GPU feature takes, as
  [Rendering](rendering.md) explains.

## 2D

- `ww demo`: balls bouncing round a window, and a paddle on the arrow
  keys or a gamepad stick. Space adds a ball, R resets. `-gpu vulkan`
  draws it through Vulkan instead of OpenGL.
- `ww swarm`: 10,000 critters wander a walled tilemap while you collect
  coins with WASD, the arrow keys or a stick; the mouse wheel zooms.
  `-count N` sets how many critters, `-zoom 0.19` shows the whole map,
  `-gpu` picks the backend as for `demo`, and `-threads N` sets how many
  worker threads step the critters (one fewer than the CPU has, by
  default; 0 steps them all on the main thread).
- `ww batch`: 20,000 bouncing sprites through the sprite batcher, with
  text.
- `ww gl` and `ww vk`: a spinning triangle on OpenGL 3.3 or Vulkan 1.3,
  the smallest check that a window, a context and a shader all work; `vk`
  names the GPU it found.
- `ww particles`: a million particles a compute shader moves on the GPU,
  drawn with an indirect draw whose count the GPU writes itself.

## 3D

- `ww caps`: what the GPU offers past what every machine runs, and the
  path each feature takes on it. Every Vulkan scene prints this in one
  line as it starts.
- `ww world`: a camera circling cubes and spheres on a wide ground
  scattered with 8,000 rocks, lit by the sun and the sky. The camera
  circles until a key is pressed, then flies: WASD moves, Q and E go down
  and up, the arrows turn, shift hurries.
  - `-model FILE` stands a glTF, glb or cooked model in the middle, and
    `-scan FILE` stands a scanned one in front of it, drawn through
    virtualized geometry.
  - `-lights N` lights the dusk with N drifting point lights, and
    `-polished` lays a ground of polished steel that mirrors the world.
  - `-time HOUR` draws the sky from Earth's atmosphere with the sun where
    it stands then; `-clouds C` covers that much of the sky, 0 to 1;
    `-rain R` rains and wets the ground, 0 to 1; `-river` winds a river
    across the field.
  - `-aperture F -shutter S -iso I -focus M` sees through a physical
    camera, and `-focal MM` zooms to what a full-frame lens that long sees.
  - `-still` holds the camera and the world still; `-reference` path traces
    it, on GPUs that trace rays.
- `ww ocean`: open sea to the horizon, its waves raised by `-wind W`
  metres a second and simulated on the GPU.
- `ww gi`: a room lit through a gap in its roof, red wall and green wall,
  the sun's light bounced about by light probes `-spacing M` apart;
  `-no-gi` lights it by the sky alone, and `-fog` fills it with fog the
  sun shines through in shafts.
- `ww characters`: a scanned head lit as skin, with hair grown over it
  (`-strands N`), a pair of eyes, a swatch of cloth with sheen, and a
  scanned face playing a captured performance (`-moment S` holds it).
- `ww dense`: a field of boulders, each a copy of one virtual mesh of
  147,000 triangles, the GPU picking each part's detail by distance and
  leaving out what's hidden. `-side N` sets the field, `-rings N` the
  boulder's detail, `-budget MB` caps the triangles kept loaded, `-cooked
  FILE` streams the boulder from a cooked file, `-no-occlusion` draws
  hidden parts too, and `-scale S` draws at that share of the window's
  size, anti-aliasing building it back up.
- `ww openworld`: rolling ground 4 km across in 256 m cells, streamed in
  and out round a camera flying corner to corner; `-walk` has a character
  walk it instead.
- `ww city`: a city two kilometres across grown from `-seed N`, at golden
  hour, `-cars N` driving it and `-people N` walking it; `-still` holds
  them.

- `ww valley`: a town, its river and its farms in a valley between
  mountains, shown as a trailer through a day and a year. Enter, a click or
  any of WASD takes over with a drone: the mouse looks, Space and Ctrl go up
  and down, shift hurries, the wheel zooms, 1 to 4 change the season, R
  brings rain or snow and T winds the clock on. A gamepad flies it too.
  - `-fly` begins with the drone; `-moment S` begins S seconds in.
  - `-eye X,Y,Z -at X,Y,Z` holds the camera, `-time HOUR`, `-season NAME`,
    `-rain R` and `-clouds C` set the weather there.

`-profile` on the 3D scenes prints each render pass's average time on the
GPU when they end. `ww characters`, `ww city` and the scan need
`scripts/fetch-assets.sh` run first.

## Systems

- `ww physics`: balls raining on a pyramid of 91 crates, with how many
  bodies are awake. `-balls N` sets how many fall.
- `ww walk`: a fox walking a level in third person: WASD walks, the arrows
  turn, space jumps; left alone, it tours the level. The level is
  `assets/scenes/walk.toml`, rebuilt whenever it's saved; `-scene FILE`
  loads another. `-scene assets/scenes/city.toml` walks a city, where E
  gets into the car at the kerb and `-drive` drives it. `-hot` plays by
  the `walkplay` library, swapped in on every `fun build walkplay`
  without restarting. `-mods fun-out/mods` plays along with the sample
  [mods](mods.md) `ww mods` builds.
- `ww netwalk`: players walking a level together through a server, over a
  simulated connection with latency and loss. Without `-window`, bots
  walk and it checks every client agrees with the server; with it, you
  steer the first player.
- `ww host`, `ww join` and `ww directory`: the same walk across machines.

## Tools

- `ww new`, `ww run`, `ww serve`, `ww package`: [games](games.md).
- `ww mods`: builds the mods under `mods/`, as [Mods](mods.md) shows.
- `ww edit`: the [scene editor](scenes.md#the-editor).
- `ww cook IN OUT`: cooks a model, as [Models and scans](models.md)
  describes.
- `-record FILE` on any scene or game: a [recording](recording.md) of it.
- `ww check`: what CI asks of the frames scenes save, and of the tutorial.
