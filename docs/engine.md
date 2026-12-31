# How the engine is built

## Layers

Each layer only reaches down:

| Layer | What's in it |
|---|---|
| Editor and tools | The scene editor, the profiler, `ww` and its commands |
| Gameplay | A game's own code, in Fun, hot-reloaded where it's built as a library |
| Engine systems | Entities, physics, characters, animation, networking, audio, jobs, streaming |
| Renderer | The render graph, the 2D batcher, the 3D renderer, GPU skinning, virtualized geometry |
| GPU layer | One interface over OpenGL and Vulkan, shaders written once |
| Platform | Window, input, files, sockets, threads, time |

Gameplay is written in Fun itself, as the engine is: one language, one
compiler and one set of editor tools from the engine to the game, and
nothing between game code and the frame.

## Ports and adapters

Every subsystem is a port: a Fun shape saying what game code may ask of
it, in the engine's own types. The library or engine doing the work sits
behind it as an adapter.

- `Gfx` (`gfx`) is what 2D scenes draw and read input through, on OpenGL
  (`gfx_gl`) or Vulkan (`gfx_vk`).
- `Scene3D` (`scene3d`) is what the 3D world is drawn through, on Vulkan
  (`render3d_vk`).
- `Physics` (`physics`) is what rigid bodies and characters are simulated
  through, on Jolt Physics (`physics_jolt`).
- `Transport` is how the network sends packets: UDP (`transport_udp`), or
  a simulator adding latency, jitter and loss (`transport_sim`).
- `Matchmaker` is how players find a game: a directory server.
- `Mods` (`mods`) is what [mods](mods.md) run through, on WAMR
  (`mods_wamr`), and `ModApi` what they may ask of the game.
- `MovieWriter` (`movie`) is what a [recording](recording.md) is written
  through: PNG files (`movie_frames`), a GIF (`movie_gif`), Windows's own
  encoders (`movie_windows`) or ffmpeg (`movie_ffmpeg`).

Where a port sits on a hot path, a type alias picks the adapter when the
game is built: `scene3d_host` makes `SceneRenderer` the Vulkan renderer,
`physics_host` makes `PhysicsEngine` the Jolt one, and `mods_host` makes
`ModRuntime` the WAMR one. Scenes call it directly, with no dispatch, and
the compiler still checks the adapter keeps the port's contract, since it
implements the shape. Swapping one is changing that alias. Ports offer
whole-frame calls where they matter, such as every body's pose at once,
so a frame costs one call rather than one per object.

## Machines

Whirlwind runs on every platform, low-end ones included. Features a GPU
may lack, ray queries, mesh shaders, 64-bit atomics, are extra paths
taken only where the GPU reports them, and the paths every GPU runs stay
the baseline; see [Rendering](rendering.md#gpu-paths). CI runs on macOS
through MoltenVK, and on Linux and Windows on software Vulkan.

## Modules

`src/whirlwind/` is the engine, a package of its own with a folder a
system. Games depend on it and import what they use by folder:

```fun
use deps.whirlwind.game.game;
use deps.whirlwind.math.vmath;
```

`src/ww/` is the `ww` command, built on the engine the way a game is:
`commands/` for the project tools and `scenes/`, a folder each. What only
one scene needs stays in its folder; what a second could use goes into
the engine.

| Folder | What's in it |
|---|---|
| `core` | `app` (the fixed-timestep frame loop), `clock`, `jobs` (work-stealing threads), `files` (where shipped files are), `logs`, `profiler`, `hotlib` and `watch` (hot reloading), `ecs`, `types`, `color`, `ranges` |
| `platform` | `platform` (windows), `input`, `keys`, `memory` (what's used of it), `glfw` |
| `math` | `vmath` (vectors, matrices, quaternions), `math`, `noise`, `frustum` |
| `assets` | `gltf`, `model`, `image`, `png`, `jpeg` |
| `geometry` | `mesh`, `simplify`, `fracture`, `solids` and `movers` (what small things bump into); `cluster`, `virtual_mesh` and `virtual_pages` for virtual geometry |
| `text` | `ttf`, `font`, `raster`, `lettering` |
| `render` | 2D: `gfx`, `sprite`, `tilemap`, `camera`. 3D: `scene3d`, `camera3d`, `shadow`, `probes`, `atmosphere`. The backends are in `gl` and `vulkan` |
| `physics` | `physics`, `character`, `vehicle`, `destruction`, and `physics_jolt` behind them |
| `animation` | `animation`, `bvh`, `motion` (motion matching), `retarget`, `springs`, `mannequin` |
| `audio` | `audio`, `wav`, `soundscape`, `rainfall`, `singers` |
| `world` | `scene`, `level`, `props`, `cells`, `terrain`, `ground`, `river`, `regions`, `heights` |
| `city` | `citygen` and what draws and runs a city: `traffic`, `crowd`, `drivers` |
| `life` | `walkers` and what they do in `acting`, `birds`, `shoal`, `clearance` |
| `ui` | `ui` (immediate-mode widgets), `hud`, `loading`, `gizmo`, `profile_overlay`, `memory_meter` |
| `net` | `transport`, `connection`, `replication`, `netsync`, `lagcomp`, `rollback`, `matchmaking` |
| `game` | `game`, `netgame`, `avatar`, `drone`, `play_area` |
| `edit` | `editor` |
| `movie` | `recorder` and the writers it records through |
| `mods` | `mods`, and `mods_wamr` behind it |

The [API reference](api/index.md) has every module's public items. The
bindings to joltc and WAMR are generated from their headers by
`scripts/gen-jolt.sh` and `scripts/gen-wamr.sh`.
