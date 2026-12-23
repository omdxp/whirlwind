# Whirlwind

A 2D and 3D game engine written in [Fun](https://github.com/omdxp/fun).

## Building

Whirlwind builds on macOS, Linux and Windows. It needs `fun` on `PATH` and
GLFW, which the script puts in `vendor/glfw` as a static library:

```sh
bash scripts/fetch-glfw.sh
fun build
./fun-out/bin/ww demo
```

Per platform:

- **macOS**: nothing else to install. For `ww vk`, Vulkan through MoltenVK:
  `brew install vulkan-loader molten-vk`, or the LunarG Vulkan SDK.
- **Linux**: GLFW is built from source, which needs cmake and the X11
  headers, on Ubuntu `sudo apt-get install cmake libx11-dev libxrandr-dev
  libxinerama-dev libxcursor-dev libxi-dev`. `libopenal1` adds sound and
  `libvulkan1` with a Vulkan driver runs `ww vk`.
- **Windows**: the MSVC toolchain (a Developer Command Prompt or `vcvars64.bat`),
  with the script run from Git Bash. For sound, OpenAL Soft's `soft_oal.dll`
  or `OpenAL32.dll` next to `ww.exe` or on `PATH`.

Physics runs on Jolt Physics through joltc, its C interface, which this
script builds as a shared library in `vendor/joltc` (it needs git, cmake
and a C++ compiler):

```sh
bash scripts/fetch-jolt.sh
```

OpenGL, Vulkan, OpenAL and joltc are loaded while `ww` runs rather than
linked, so it starts on any machine; without OpenAL it plays silently, and
without joltc only `ww physics` can't run.

`ww demo -frames 120 -shot frame.png` stops after 120 frames and saves the last
one, which is how CI runs it.

## Scenes

- `ww demo`: balls bouncing around a window, and a paddle on the arrow keys
  or a gamepad stick. Space adds a ball, R resets.
- `ww swarm`: 10,000 critters wander a walled tilemap while you collect coins
  with WASD, the arrow keys or a gamepad stick; the mouse wheel zooms.
  `-count N` sets how many critters, `-zoom 0.19` shows the whole map, and
  `-uncapped` turns vsync off so the closing line reports the real average
  frame rate. `-gpu vulkan` draws it through Vulkan instead of OpenGL;
  `demo` takes `-gpu` too. Critters step in slices on a job system;
  `-threads N` sets its worker threads (default one fewer than the CPU
  count, 0 runs every slice on the main thread).
- `ww gl`: a spinning triangle, the smallest check that a window, an
  OpenGL 3.3 core context and a shader all work.
- `ww batch`: 20,000 bouncing sprites through the sprite batcher, with text
  in the built-in font. `-count N` and `-uncapped` work as in `swarm`.
- `ww vk`: the same spinning triangle as `ww gl`, drawn through Vulkan 1.3
  from the same shader source; it names the GPU and the Vulkan version it
  found.
- `ww caps`: what the GPU offers beyond what every machine runs (draw
  indirect count, 64-bit atomics, fragment barycentrics, ray queries, mesh
  shaders) and the path each feature takes on it, fast or fallback. Every
  Vulkan scene prints the paths in one line as it starts. Any command takes
  `-paths draw-count=fallback,ray-query=fast` to force paths for comparison,
  for `draw-count`, `visibility-buffer`, `compute-raster`, `ray-query` and
  `mesh-shaders`; a
  fast path the GPU can't take is refused with the reason.
- Any scene takes `-size 2560x1440` to open its window at that size in
  place of its own, to measure at the resolution a game would run at.
- `ww world`: a camera circling cubes and spheres on a wide ground
  scattered with 8,000 rocks, lit by the sun and the sky, with shadows and
  depth, through Vulkan; it shows how many meshes were drawn, of how many,
  in how many draw calls. `-lights N` sets the sun and lights the dusk
  with N drifting point lights. The camera circles until a movement key is
  pressed, then flies: WASD to move, Q and E down and up, the arrow keys
  to turn, shift to hurry. `-model FILE` stands
  a glTF, glb or cooked model in the middle, `-scan FILE` a scanned one
  before it; `-uncapped` works as in `swarm`.
- `ww physics`: balls raining on a pyramid of 91 crates, simulated by the
  physics engine and drawn through Vulkan, with how many bodies are awake.
  `-balls N` sets how many fall (400 by default); `-uncapped` works as in
  `swarm`.
- `ww walk`: a fox in third person on a level of stairs, a platform, a
  ramp and a pile of crates to shove through, looking about while it
  stands and walking or running by how fast it goes. The level is the
  scene file `assets/scenes/walk.toml`; `-scene FILE` loads another. WASD walks
  relative to the camera, the arrow keys turn it and space jumps; left
  alone, the character tours the level itself, jumping when stuck.
  `-scene assets/scenes/city.toml` walks a city instead, where E gets
  into the car at the kerb (WASD drives, space is the hand brake) and
  `-drive` drives it. `-uncapped` works as in `swarm`.
- `ww cook IN OUT`: reads a glTF or glb model and writes it as a cooked
  model, which loads with no parsing:
  `ww cook assets/models/lantern/Lantern.gltf fun-out/lantern.wwm`. A
  model of 65,536 triangles or more that isn't skinned, such as a
  photogrammetry scan, is cut into virtual geometry as it's cooked: drawn
  only as finely as it's seen, its clusters streamed from the cooked file,
  its textures read whichever path the GPU takes.
- `ww particles`: a million particles a compute shader moves on the GPU,
  drawn with an indirect draw whose count the GPU writes itself, so the CPU
  never touches them after the first frame. Vulkan only; `-count N` and
  `-uncapped` work as in `swarm`.
- `ww dense`: a field of 40 by 40 boulders, each a copy of one virtual mesh
  of about 147,000 triangles, the GPU picking each part's detail by distance
  and leaving out what's hidden. `-side N` sets the field, `-rings N` the
  boulder's detail, `-no-occlusion` draws hidden parts too, `-no-aa` turns
  anti-aliasing off, `-scale S` draws the world at that share of the
  window's size, `-budget MB` caps the triangles kept loaded and `-cooked
  FILE` streams the boulder from a cooked file. `-profile` prints each
  render pass's average time on the GPU, as it does in `openworld` and
  `gi`.
- `ww openworld`: rolling ground 4 km across in 256 m cells, each with its
  own boulders, streamed in and out around a camera flying corner to
  corner, faded into the horizon by height fog. `-walk` has a character
  walk it on each cell's ground in the physics world; `-speed M` and
  `-radius M` set how fast it goes and how far cells load.
- `ww characters`: a scanned head lit as skin, its light bled through
  the surface, with short hair grown over it, a pair of eyes, a swatch
  of cloth with sheen, and a scanned face playing a captured performance
  through its 52 expression shapes, blended on the GPU (`-moment S` holds
  it). Run `scripts/fetch-assets.sh` first; `-reference` path traces it,
  following light under the skin.
- `ww city`: a city two kilometres across grown from a seed (`-seed N`),
  at golden hour, the low sun raking down a street of brick, plaster and
  concrete buildings with glazed windows, cells streamed in round the
  camera. `-cars N` drive it and `-people N` walk it (5000 and 10000),
  stopping at its signals; `-still` holds them where they are. Run `scripts/fetch-assets.sh` first; `-reference` path traces it.
- `ww gi`: a room lit through a gap in its roof, red wall and green wall,
  the sun's light bounced about by light probes 1.5 m apart (`-spacing M`
  sets it; `-no-gi` lights it by the sky alone). `-fog` fills it with fog
  and lays rafters across the gap, so the sun comes through in shafts.
- `ww netwalk`: players walking a level together through a server, over a
  simulated connection with latency and loss. Without `-window`, bots walk
  and it checks every client agrees with the server on where the crates
  end up; with it, you steer the first player. A scene cut into regions
  runs a server for each, and it checks players were handed across.
- `ww host`, `ww join` and `ww directory`: the same walk across machines.
  `host` serves it and plays in a window, `join -address HOST:PORT` plays
  a hosted walk, and `directory` lists hosted games for `join -directory`
  to find by name.

## Making a game

A game is a Fun package depending on the engine. `ww new NAME [-in DIR]`
makes one: a level in `scenes/main.toml` (boxes, crates to shove, coins
and a goal, and who it's played as), the fox to play it as under
`assets/`, and two source files. `src/main.fn` opens the scene through the
engine's game runtime; `src/play.fn` is the gameplay, a `Gameplay` the
runtime tells when the game starts, each fixed step before the player
moves, and each frame once the world is drawn. Here it's a small game:
take every coin, then reach the goal. Coins and the goal are the scene's
markers, which gameplay finds by kind and the editor places.

A scene can also grow a city from a seed (`[city]` with `seed` and
`size`): streets, buildings, parks and trees, solid to walk among and
streamed in around the player, with `cars` driving it and `people`
walking it, who stop for and step round the player. A `[[car]]` parks a
car the player can get into and drive. Each `[[lot]]` edits what a lot holds by
hand, a building of so many storeys and walls, a park, or nothing. A
`[[box]]` with `breaks = N` is cut into N convex pieces ahead of time and
breaks into them when something hits it faster than its `strength`, each
piece flying off as its own body; played together, the servers break
things and every player sees the same pieces. The city has a concrete
barrier across the parked car's lane, and a scanned boulder of 771,724
triangles in its park.

The player is a model with clips blended by speed, or, with `motion =
"assets/mocap/100style"` in `[player]`, a plain body moved by motion
matching: every frame of 100STYLE's motion capture (fetched with the
assets) is described by its feet, hips and the path ahead, and a few
times a second the frame best matching the pose and the way the player
is steered takes over, the jump smoothed out. The city's player moves
this way.

In the game's directory, `ww run` cooks every model under `assets/` that
changed into `cooked/`, builds the game with `fun build`, puts the engine's
font and Jolt's library beside it, and plays it; options after `run` go to
the game, as `ww run -frames 600 -shot last.png`. `ww cook` only cooks.
Saving the scene while the game runs rebuilds the level in place. The
game finds its files beside its executable first, then where it runs, so
the same layout works packaged.

A game is played together the same way: `ww run -host` plays it and
hosts it on port 4040 (`-port`, `-seats` to change), `ww run -join
HOST:PORT` joins a host, and `ww serve` runs the game's dedicated server,
a second program `ww new` makes, the same scene served with no window.
With `-directory HOST:PORT`, a host or server is listed in a `ww
directory` under `-name`, and a player with no address finds it there by
that name. The server owns the world; each player's game moves its own
player at once by predicting where the server will put it, and draws the
crates and everyone else from the server's snapshots.

A scene cut into regions (`[regions]` with lines at `x` and `z`) is
shared by a server for each region. A player or crate crossing a line is
handed to the next region's server, and each server keeps its
neighbours' players and crates near the line as moving stand-ins. A host
serves every region; `ww serve -region N -directory HOST:PORT` serves one,
finding the others in the directory. Played together, a city's cars and
people move on the servers, each in its region's, so every player sees
the same traffic, and it stops for all of them. A scene's parked cars are
the servers' too: any player gets in and drives, and a car crossing a
line goes to the next region's server with its driver.

`ww package` ships a game: it cooks the models, builds the game for
release, and zips it into `dist/NAME-VERSION-OS-ARCH.zip`, one folder
holding the game and its dedicated server, Jolt's library beside them and,
on Windows, the Visual C++ runtime they were built against, the engine's
font, the scenes and cooked models, every licence notice under `assets/`
in `licences/`, and a short README. Unzipped anywhere, it runs on a
machine with nothing installed but a Vulkan driver, wherever it's started
from. Each system packages its own; CI packages the new game on all three.

The runtime opens the window and renderer, builds the scene's boxes into
a physics world, walks the player by WASD relative to the camera (the
arrows turn it, space jumps), poses their model by speed, and follows them
with the camera. A gameplay reads and changes `Game`: `g.control` before
the player moves, `g.scene.player` for how they move, `g.note` for lines
over the frame.

### Editing scenes

`ww edit` opens the game's scene (or `-scene FILE`) in the editor: click
to select, drag the handles to move, turn and size, edit by number in the
inspector, place models from `assets/` as solid props, grow a city and
make any of its lots a building, a park or nothing, Ctrl+S to save and F5
to play beside it. `ww help` lists the keys.

### Profiling

F3 in a game (and in `ww walk`) shows where each frame's time goes, over
the last four seconds of frames: a graph of how long each took against
the time a frame has at 60 and at 30 a second, the slowest zones on the
CPU, the slowest passes on the GPU (timed on Vulkan), and, played
together, the bytes and packets a second each way, the round trip, the
share lost and the size of the latest snapshot. `-profile` shows it from
the start and prints a summary when the game ends; `-trace FILE` writes
every frame's zones and passes as a trace that Perfetto or
chrome://tracing opens. The frame loop times starting, stepping, drawing
and showing each frame; the game runtime times its gameplay, player,
physics, server, client, prediction and drawing inside those, and
gameplay can time its own with `prof_zone("name")` and the zone's `end()`.

## What's in the engine

`src/whirlwind/` holds the engine, one module per system:

- `app`: the fixed-timestep frame loop, which blends drawing between
  simulation steps, and `clock`, the clock behind it.
- `gfx`: what scenes draw and read input through. `gfx_gl` is its backend
  on OpenGL and `gfx_vk` on Vulkan; `gfx_host` opens either by name, and
  a scene written against `Gfx` runs unchanged on both.
- `platform`: a GLFW window with an OpenGL 3.3 core context, input and
  time. `png` writes frames to disk.
- `vmath`: `Vec3`, `Vec4`, `Mat3`, `Mat4` and `Quat` on `std.simd`, with
  projections and a view matrix. `math` holds 2D helpers on `Vector2`.
- `ecs`: entities with generations, components in packed sparse-set
  stores, and a schedule of systems.
- `png`: reads PNG files of every color type and bit depth into RGBA
  pixels, and writes them.
- `camera3d`: a camera that flies, moved and turned by keys each frame.
- `gltf`: loads glTF 2.0 and glb files, with buffers beside them or
  inline as base64, into a `model`: meshes, materials and the parts placing
  them, and for a skinned model its skeleton and animation clips. `model` also cooks a model to a file and loads it back.
- `mesh`: triangle meshes on the CPU, eight floats a vertex, with cubes,
  planes, spheres and capsules made in code.
- `sprite`: texture atlases, frame animation, and a canvas for drawing
  atlas images in code.
- `camera` and `tilemap`: a following, zooming 2D camera, and tilemaps
  that draw only what the camera sees.
- `input`: named actions bound to keys, mouse buttons and gamepad controls.
- `scene3d`: what scenes draw a 3D world through: meshes and models
  uploaded once and drawn by handle, a camera, the sun, the sky and point
  lights. `render3d_vk` in `src/gpu/` implements it on Vulkan, and
  `scene3d_host` picks the renderer at build time, so scenes call it
  directly and changing renderers is one line.
- `scene`: a level as data, its boxes, the models placed in it, markers, where the player starts, a tour
  of stops and who it's played as (their model, clips, size and pace),
  saved and loaded as TOML a person or a tool can edit.
- `game`: the game runtime above, `level` a scene's boxes as bodies, and
  `avatar` a player drawn as their model, posed by speed, or as a box.
- `netgame`: playing together: the authoritative server, a player's
  client and the prediction of its own player, the snapshots they share,
  finding a game in a directory, and a world shared by region servers
  (`regions` cuts it). The game runtime and the networked
  walk both play through it.
- `props`: models placed in scenes, the boxes solid ones stand in, and
  the models a renderer draws them with.
- `editor`: the scene editor; `ui` the immediate-mode widgets it's built
  from, and `gizmo` the view, picking and handles for working on a 3D
  world through the screen.
- `profiler`: the frame profiler, its zones, GPU passes and network for
  the frames kept, and the trace it writes; `profile_overlay` draws it
  over a frame.
- `files`: where a program's shipped files are, beside its executable
  first, then where it runs, and where a model's cooked form goes.
- `animation`: skeletal animation: clips sampled into poses, poses
  blended, and an animator whose states play a clip or blend several by a
  parameter, crossfading when a parameter crosses a threshold. A pose ends
  as one matrix a joint, which `Scene3D` draws a skinned model with.
- `jobs`: a job system with work stealing: worker threads with a queue
  each, `parallel_for` over slices, and counters to wait on.
- `physics`: what scenes simulate rigid bodies through: boxes, spheres and
  capsules that are static, kinematic or dynamic, stepped, read back a
  whole frame's poses at a time, and cast rays against. `physics_jolt`
  implements it on Jolt Physics, and `physics_host` picks the engine at
  build time, so scenes call it directly and changing engines is one line.
  Characters are capsules the engine walks: they slide along walls,
  climb steps, keep to the ground going down slopes and shove what they
  walk into. `character` builds a walker on them, with gravity, jumping
  and easing up to speed, the same on any engine.
  `src/jolt/` holds the joltc bindings, generated with `fun bindgen` by
  `scripts/gen-jolt.sh`.
- `audio`: sound effects on OpenAL, plus tones generated in code.
- `types`, `keys` and `color`: the vectors, rectangles, colors and key
  codes every part shares.

`src/gpu/` is Whirlwind's own renderer: `gl` loads the OpenGL functions it
calls at run time, `shader` compiles GLSL programs, `texture` uploads
images, and `batch` turns sprites, rectangles and text into quads, a draw call per
texture, drawn by `batch_gl` on OpenGL or `batch_vk` on Vulkan. `font8x8` holds the built-in font, public
domain 8 by 8 glyphs. `vkcontext` is the Vulkan side so far: the instance, the
window's surface, the device, the swapchain, frames drawn with dynamic
rendering, and buffers in GPU memory or the CPU's. One timeline semaphore
counts the GPU's finished submits: a frame slot waits only for its own
last frame, and a texture or image no longer needed is freed once the
frames using it are done, without stalling the GPU. `vkpipeline` builds
graphics and compute pipelines from SPIR-V. `rendergraph` plans a frame's
passes from the images and buffers each writes and reads, dropping passes
nothing shown needs and working out how each one's use changes between
them; `rendergraph_vk` runs that plan with the image and buffer barriers
it implies, in images it sizes to the window. `render3d_vk` draws meshes with
glTF's metallic-roughness materials (base color, metallic-roughness,
normal and emissive textures, mipmapped) and depth in a world pass ahead
of the sprites, shadowed by the sun, and lit by a sky drawn
behind the world: its colors light surfaces from every side, and shiny
ones reflect it, blurred as they roughen. Draws are culled against the
camera's view and each cascade's (`frustum` tests a bounding sphere
against a view's six planes), and the copies of a mesh left are drawn in
one instanced call, each reading where it is and its material from an
instance buffer. Where the GPU has ray queries, the sun's shadows are
traced: `accel_vk` keeps a bottom-level acceleration structure for every
mesh, streamed terrain cell and virtual mesh at full detail, built once
and compacted, one for each skinned copy refitted to its pose every frame,
and a top level over everything drawn, rebuilt every frame; each pixel
sends one ray toward a point on the sun's disc, a different one each
frame, which anti-aliasing turns into the penumbra the sun's size casts.
A smooth surface traces its reflection the same way, one ray a pixel
drawn from its gloss, and sees what's really there.
Every other GPU draws three cascaded shadow maps (`shadow` fits them) in
a pass of their own, and reflects the sky.
The sky can be drawn from Earth's atmosphere (`Scene3D.atmosphere`, `ww
world -time HOUR`): air, haze and ozone worked out into tables after
Hillaire's method, so the sky is blue by day and reddens round a low sun,
and the sun's light reaching the ground is what the air lets through.
Clouds fill a layer of that sky (`Scene3D.clouds`, `ww world -clouds C`):
shaped from tiling Perlin-Worley noise, marched for the camera at half
the frame's size, lit by the sun through the cloud in its way with light
scattered many times approximated in octaves, and drifting with the wind.
They shade the ground, and everything lit by the sky sees them.
The sea (`Scene3D.draw_ocean`, `ww ocean`) is waves simulated on the GPU
every frame after Tessendorf, a Phillips spectrum for the wind summed by
FFTs, as tall as a sea that wind raises, choppy, and foaming on as much of
it as whitecaps cover at sea in that wind. A grid round the camera moved
by them is drawn as any surface, with each pixel's slopes and their spread
for roughness far off, and traced by rays, so the reference sees it too.
Rain (`Scene3D.rain`, `ww world -rain R`) falls in streaks round the
camera and wets what it falls on after Lagarde: porous surfaces darken,
every surface takes a smooth film of water, and puddles gather where the
ground dips, mirrors stirred by rings where drops land.
Rivers are ribbons `river_mesh` lays along a path, drawn with
`Scene3D.draw_water` (`ww world -river`): ripples drifting downstream at
the flow's speed and foam along the banks, shaded and traced like any
surface.
A physical camera (`Scene3D.physical_camera`, `ww world -aperture F`)
exposes by aperture, shutter and film speed as a camera does, blurs what's
out of focus by the circle of confusion its lens gives, smears what moves
while the shutter is open, and darkens the corners; the path tracer sees
through the same thin lens.
Where rays are traced, the world can also be path traced as a reference
to check the drawn picture against (`Scene3D.path_trace`, `ww world
-reference`, `ww gi -reference`): `reference_vk` adds one path a pixel each
frame while nothing moves, bouncing with the same materials, the sun and
point lights sampled at every bounce, fog scattering the light between
surfaces. Point lights are clustered: a compute pass cuts the view
into tiles by slices of depth and lists the lights reaching each, and
shading reads only its own cluster's list. Skinned meshes are bent by
`skin_vk`, a compute pass ahead of the shadows writing each one's posed
vertices to a buffer of the frame's own, which every later pass draws as
it would any mesh. `particles_vk` adds a
compute pass ahead of the scene that moves GPU particles and writes the
draw for the ones on screen. `vgeometry_vk` draws virtual meshes: a
compute pass picks each copy's clusters at the detail their distance
needs and leaves out what's hidden behind nearer ones, and their triangles
are streamed in a page at a time within a budget. Where the GPU has mesh
shaders, a workgroup draws each picked cluster whole, every vertex placed
once; elsewhere the clusters' triangles are expanded into one index list
and drawn by a single indexed draw. Where 64-bit atomics
allow, they're drawn into a visibility buffer and shaded once a pixel,
with clusters only a few dozen pixels across rasterized by a compute
shader. `taa_vk` anti-aliases the world over time, finding where each
pixel was last frame from its depth, or from a motion pass for what moved
on its own. Light probes round the camera light surfaces with what the
sun's light bounces off. Where rays are traced, 128 of them a frame each
gather light along 256 rays spread over the sphere and turned a new way
every frame: a ray meeting a surface sees its colour lit by the sun, where
a second ray says the sun reaches it, and by what the probes gathered
there last time, so light bounces on and on; one meeting a surface from
behind marks its probe as inside something, which then gives no light, so
none leaks through walls. Elsewhere a few a frame are captured as six
small cube faces. `fog_vk` draws fog
through a grid of froxels along the view, lit by the sun where its rays or
shadow maps say it reaches, so light through a gap shows as shafts; and `lens_vk` adds
bloom, an exposure that follows how bright the frame is, and tone
mapping. The
Vulkan backend draws every frame through it: the scene into an image of
its own, then a last pass through `shaders/post.frag`, where effects on
the whole frame go. `src/vulkan/` holds the Vulkan bindings, loaded at run time,
and `src/glfw/` the GLFW bindings.

## Shaders

Shaders are written once, in `shaders/`, in Vulkan's GLSL with per-draw
values in a push constant block. `scripts/build-shaders.sh` compiles each
one to SPIR-V for Vulkan and to GLSL 330 for OpenGL, into
`src/gpu/shaders.fn`. Those in `shaders/vulkan/` use what only Vulkan has
here, as compute shaders and storage buffers, and get no GLSL. That file is committed, so building Whirlwind needs
neither tool; after editing a shader, run the script, which needs
`glslangValidator` and `spirv-cross` (Homebrew `glslang spirv-cross`,
Ubuntu `glslang-tools spirv-cross`).

## Assets

`assets/models/` holds sample models from the Khronos glTF Sample Assets,
each with its own `LICENSE.md`; all of them are CC0 but the fox, credited
below. The Lantern's
textures are too large to keep here, so `scripts/fetch-assets.sh`
downloads them from a pinned commit and checks each one's SHA-256; run it
before drawing the textured Lantern.

The fox in `assets/models/fox` walks `ww walk`. Its model is CC0, by
PixelMannen; its rigging and animation are CC-BY 4.0, by tomkranis
(https://sketchfab.com/tomkranis); its conversion to glTF is CC-BY 4.0,
by AsoboStudio and scurest. `assets/models/simple-skin` is CC0.

The text font in `assets/fonts/atkinson` is Atkinson Hyperlegible, by the
Braille Institute of America, under the SIL Open Font License 1.1 (its
`OFL.txt` alongside).

## License

MIT, see [LICENSE](LICENSE). The models, typeface and other works by others in the repository, and the libraries the build downloads, keep their own licenses, listed with their credits in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
