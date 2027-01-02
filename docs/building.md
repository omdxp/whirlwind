# Building

Whirlwind builds on macOS, Linux and Windows. It needs
[Fun](https://github.com/omdxp/fun) on `PATH`, at the version `fun.toml`
names as `min_fun_version` or later, and a C compiler Fun can use.

```sh
bash scripts/fetch-glfw.sh
bash scripts/fetch-sdl.sh
bash scripts/fetch-jolt.sh
bash scripts/fetch-wamr.sh
bash scripts/fetch-wasi-sdk.sh
bash scripts/fetch-moltenvk.sh
bash scripts/fetch-fsr.sh
bash scripts/fetch-openal.sh
bash scripts/fetch-assets.sh
fun build
./fun-out/bin/ww demo
```

- `fetch-glfw.sh` puts GLFW, the window and input library, in
  `vendor/glfw`.
- `fetch-sdl.sh` puts SDL in `vendor/sdl`, which reads gamepads and works
  their motors, triggers and lights. Without it gamepads are read through
  GLFW and don't shake.
- `fetch-jolt.sh` builds joltc, the C interface to Jolt Physics, as a
  shared library in `vendor/joltc`. It needs git, cmake and a C++
  compiler, and takes a few minutes. Jolt is built deterministic with
  strict floating point, so the same world steps the same on every
  machine.
- `fetch-wamr.sh` builds WAMR, the WebAssembly runtime that runs
  [mods](mods.md), as a shared library in `vendor/wamr`, with the same
  tools as Jolt.
- `fetch-wasi-sdk.sh` downloads wasi-sdk into `vendor/wasi-sdk`, which
  `fun build` compiles mods to WebAssembly with; point `WASI_SDK_PATH` at
  it. Only mods need it, and only to build them.
- `fetch-moltenvk.sh` puts MoltenVK, which draws Vulkan with Metal, in
  `vendor/moltenvk`, on macOS; elsewhere it does nothing. Games ship it.
- `fetch-fsr.sh` puts AMD's own build of FidelityFX Super Resolution 3.1
  in `vendor/fsr`, on Windows; elsewhere it does nothing. Without it the
  engine's own upscaling does its work.
- `fetch-openal.sh` puts OpenAL Soft's own build in `vendor/openal`, on
  Windows, which plays every sound; elsewhere it does nothing.
- `fetch-assets.sh` downloads the sample models, textures and motion
  capture too large to keep in the repository, each checked against its
  SHA-256. Scenes that draw them say so when they're missing.
- `fun build` builds `ww`, the command every scene and tool runs through,
  into `fun-out/bin`.

The scripts are safe to run again; they skip what's already there.

## The valley

The valley's models, pictures and sounds are a download of their own,
1.37 GB, that nothing else needs:

```sh
bash scripts/fetch-valley.sh
fun build
./fun-out/bin/ww valley
```

`./fun-out/bin/valley` plays the same valley as its own program.
`fetch-valley.sh` unpacks it, 1.7 GB, into `fun-out/valley`, and the valley
is read from there unless `assets/models/valley` has the models it's made
from. It can also be downloaded ready to play from the
[releases](https://github.com/omdxp/whirlwind/releases).

## Per platform

- **macOS**: CMake for Jolt, and OpenSSL for networking,
  `brew install cmake openssl@3`. Vulkan runs through the MoltenVK
  `fetch-moltenvk.sh` puts in `vendor/moltenvk`, or without it through
  Homebrew's or the LunarG Vulkan SDK's.
- **Linux**: GLFW is built from source, which needs cmake and the X11
  headers; on Ubuntu, `sudo apt-get install cmake libx11-dev libxrandr-dev
  libxinerama-dev libxcursor-dev libxi-dev`. `libopenal1` adds sound, and
  `libvulkan1` with a Vulkan driver runs the Vulkan scenes.
- **Windows**: the MSVC toolchain (Visual Studio Build Tools with the C++
  workload), CMake for Jolt, and Git for Windows, whose Bash runs the
  scripts.

GLFW, OpenGL, Vulkan, OpenAL, joltc and WAMR are loaded while `ww` runs
rather than linked, so it starts on any machine: without OpenAL it plays
silently, without joltc only the scenes with physics can't run, and
without WAMR mods don't load.

## Checking a build

`ww demo -frames 120 -shot frame.png` stops after 120 frames and saves the
last one; every scene takes `-frames` and `-shot`. `scripts/check.sh` runs
what CI runs after building and testing: a few scenes drawn on the GPU's
fast paths, again with every fallback forced, and path traced, each frame
checked to be a picture and to agree with the others; then the
tutorial's game made, packaged, served and joined; and players walking
together over a simulated bad network. `scripts/check.sh scenes`, `systems`
and `games` are its parts, one or more at a time. Run it from the repository
root after `fun build`, `fun test .` and cooking the samples as CI does:

```sh
./fun-out/bin/ww cook assets/models/lantern/Lantern.gltf fun-out/lantern.wwm
./fun-out/bin/ww cook assets/models/coast-rocks/coast_rocks_05.gltf cooked/models/coast-rocks/coast_rocks_05.wwm
bash scripts/check.sh
```

CI also zips `ww` as a release is and tries it with nothing else of the
repository's at hand, as [Packaging](packaging.md#whirlwind-itself) says:

```sh
./fun-out/bin/ww release -out dist
bash scripts/check-release.sh dist
```

## Shaders

Shaders are written once, in `shaders/`, in Vulkan's GLSL.
`scripts/build-shaders.sh` compiles each to SPIR-V for Vulkan, and those
outside `shaders/vulkan/` to GLSL 330 for OpenGL too, into
`src/whirlwind/render/compiled/`, and writes `src/whirlwind/render/shaders.fn`, which embeds them in
the engine as it's built. Both are committed, so building Whirlwind needs
neither tool; after editing a shader, run the script, which needs
`glslangValidator` and `spirv-cross` (Homebrew `glslang spirv-cross`,
Ubuntu `glslang-tools spirv-cross`, or the Vulkan SDK). A shader with a
`// variant: X` line is compiled again with `X` defined, for GPUs that
offer what `X` needs.

## The API reference

`docs/api/` is written from the source by `fun doc`:

```sh
fun doc src/whirlwind -out docs/api
```

CI runs `fun doc src/whirlwind -out docs/api -check`, which fails when a page is out
of date, so run it after changing anything public or its doc comment.
