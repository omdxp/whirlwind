# Whirlwind

A 2D and 3D game engine written in [Fun](https://github.com/omdxp/fun).

## Building

Whirlwind builds on macOS, Linux and Windows. It needs `fun` on `PATH` and
GLFW, fetched as a static library on macOS and Windows:

```sh
bash scripts/fetch-glfw.sh
fun build
./fun-out/bin/ww demo
```

Per platform:

- **macOS**: nothing else to install.
- **Linux**: GLFW from the system, for example on Ubuntu
  `sudo apt-get install libglfw3-dev`, and `libopenal1` for sound.
- **Windows**: the MSVC toolchain (a Developer Command Prompt or `vcvars64.bat`),
  with the script run from Git Bash. For sound, OpenAL Soft's `soft_oal.dll`
  or `OpenAL32.dll` next to `ww.exe` or on `PATH`.

OpenGL and OpenAL are loaded while `ww` runs rather than linked, so it starts
on any machine; without OpenAL it plays silently.

`ww demo -frames 120 -shot frame.png` stops after 120 frames and saves the last
one, which is how CI runs it.

## Scenes

- `ww demo`: balls bouncing around a window, and a paddle on the arrow keys
  or a gamepad stick. Space adds a ball, R resets.
- `ww swarm`: 10,000 critters wander a walled tilemap while you collect coins
  with WASD, the arrow keys or a gamepad stick; the mouse wheel zooms.
  `-count N` sets how many critters, `-zoom 0.19` shows the whole map, and
  `-uncapped` turns vsync off so the closing line reports the real average
  frame rate.
- `ww gl`: a spinning triangle, the smallest check that a window, an
  OpenGL 3.3 core context and a shader all work.
- `ww batch`: 20,000 bouncing sprites through the sprite batcher, with text
  in the built-in font. `-count N` and `-uncapped` work as in `swarm`.

## What's in the engine

`src/whirlwind/` holds the engine, one module per system:

- `app`: the fixed-timestep frame loop, which blends drawing between
  simulation steps, and `clock`, the clock behind it.
- `gfx`: what scenes draw and read input through. `gfx_gl` is its backend
  on Whirlwind's own window and OpenGL renderer; a Vulkan one joins it
  later, and a scene written against `Gfx` runs on either.
- `platform`: a GLFW window with an OpenGL 3.3 core context, input and
  time. `png` writes frames to disk.
- `vmath`: `Vec3`, `Vec4`, `Mat3`, `Mat4` and `Quat` on `std.simd`, with
  projections and a view matrix. `math` holds 2D helpers on `Vector2`.
- `ecs`: entities with generations, components in packed sparse-set
  stores, and a schedule of systems.
- `sprite`: texture atlases, frame animation, and a canvas for drawing
  atlas images in code.
- `camera` and `tilemap`: a following, zooming 2D camera, and tilemaps
  that draw only what the camera sees.
- `input`: named actions bound to keys, mouse buttons and gamepad controls.
- `audio`: sound effects on OpenAL, plus tones generated in code.
- `types`, `keys` and `color`: the vectors, rectangles, colors and key
  codes every part shares.

`src/gpu/` is Whirlwind's own renderer: `gl` loads the OpenGL functions it
calls at run time, `shader` compiles GLSL programs, `texture` uploads
images, and `batch` draws sprites, rectangles and text from one vertex
buffer, a draw call per texture. `font8x8` holds the built-in font, public
domain 8 by 8 glyphs. `src/glfw/` holds the GLFW bindings.

## License

MIT, see [LICENSE](LICENSE).
