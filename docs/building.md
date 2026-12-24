# Building

Whirlwind builds on macOS, Linux and Windows. It needs
[Fun](https://github.com/omdxp/fun) on `PATH`, at the version `fun.toml`
names as `min_fun_version` or later, and a C compiler Fun can use.

```sh
bash scripts/fetch-glfw.sh
bash scripts/fetch-jolt.sh
bash scripts/fetch-assets.sh
fun build
./fun-out/bin/ww demo
```

- `fetch-glfw.sh` builds GLFW, the window and input library, as a static
  library in `vendor/glfw`.
- `fetch-jolt.sh` builds joltc, the C interface to Jolt Physics, as a
  shared library in `vendor/joltc`. It needs git, cmake and a C++
  compiler, and takes a few minutes. Jolt is built deterministic with
  strict floating point, so the same world steps the same on every
  machine.
- `fetch-assets.sh` downloads the sample models, textures and motion
  capture too large to keep in the repository, each checked against its
  SHA-256. Scenes that draw them say so when they're missing.
- `fun build` builds `ww`, the command every scene and tool runs through,
  into `fun-out/bin`.

All three scripts are safe to run again; they skip what's already there.

## Per platform

- **macOS**: nothing else to install for OpenGL. Vulkan runs through
  MoltenVK: `brew install vulkan-loader molten-vk`, or the LunarG Vulkan
  SDK.
- **Linux**: GLFW is built from source, which needs cmake and the X11
  headers; on Ubuntu, `sudo apt-get install cmake libx11-dev libxrandr-dev
  libxinerama-dev libxcursor-dev libxi-dev`. `libopenal1` adds sound, and
  `libvulkan1` with a Vulkan driver runs the Vulkan scenes.
- **Windows**: the MSVC toolchain (Visual Studio Build Tools with the C++
  workload), CMake for Jolt, and Git for Windows, whose Bash runs the
  scripts. For sound, OpenAL Soft's `soft_oal.dll` or `OpenAL32.dll` next
  to `ww.exe` or on `PATH`.

OpenGL, Vulkan, OpenAL and joltc are loaded while `ww` runs rather than
linked, so it starts on any machine: without OpenAL it plays silently,
and without joltc only the scenes with physics can't run.

## Checking a build

`ww demo -frames 120 -shot frame.png` stops after 120 frames and saves the
last one; every scene takes `-frames` and `-shot`. `scripts/check.sh` runs
what CI runs after building and testing: a few scenes drawn on the GPU's
fast paths, again with every fallback forced, and path traced, each frame
checked to be a picture and to agree with the others; then the
tutorial's game made, packaged, served and joined; and players walking
together over a simulated bad network. Run it from the repository root
after `fun build`, `fun test .` and cooking the samples as CI does:

```sh
./fun-out/bin/ww cook assets/models/lantern/Lantern.gltf fun-out/lantern.wwm
./fun-out/bin/ww cook assets/models/coast-rocks/coast_rocks_05.gltf cooked/models/coast-rocks/coast_rocks_05.wwm
bash scripts/check.sh
```

## Shaders

Shaders are written once, in `shaders/`, in Vulkan's GLSL.
`scripts/build-shaders.sh` compiles each to SPIR-V for Vulkan, and those
outside `shaders/vulkan/` to GLSL 330 for OpenGL too, into
`src/gpu/compiled/`, and writes `src/gpu/shaders.fn`, which embeds them in
the engine as it's built. Both are committed, so building Whirlwind needs
neither tool; after editing a shader, run the script, which needs
`glslangValidator` and `spirv-cross` (Homebrew `glslang spirv-cross`,
Ubuntu `glslang-tools spirv-cross`, or the Vulkan SDK). A shader with a
`// variant: X` line is compiled again with `X` defined, for GPUs that
offer what `X` needs.

## The API reference

`docs/api/` is written from the source by `fun doc`:

```sh
fun doc src -out docs/api
```

CI runs `fun doc src -out docs/api -check`, which fails when a page is out
of date, so run it after changing anything public or its doc comment.
