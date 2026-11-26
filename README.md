# Whirlwind

A 2D and 3D game engine written in [Fun](https://github.com/omdxp/fun).

## Building

Whirlwind builds on macOS, Linux and Windows. It needs `fun` on `PATH` and
uses raylib for now, fetched as a static library:

```sh
bash scripts/fetch-raylib.sh
fun build
./fun-out/bin/ww demo
```

Per platform:

- **macOS**: nothing else to install.
- **Linux**: X11 and OpenGL development packages, for example on Ubuntu
  `sudo apt-get install libx11-dev libgl1-mesa-dev libxrandr-dev libxinerama-dev libxcursor-dev libxi-dev`.
- **Windows**: the MSVC toolchain (a Developer Command Prompt or `vcvars64.bat`),
  with the script run from Git Bash.

`ww demo -frames 120 -shot frame.png` stops after 120 frames and saves the last
one, which is how CI runs it.

## Scenes

- `ww demo`: balls bouncing around a window, and a paddle on the arrow keys.
- `ww swarm`: 10,000 critters wander a walled tilemap while you collect coins
  with WASD, the arrow keys or a gamepad stick; the mouse wheel zooms.
  `-count N` sets how many critters, `-zoom 0.19` shows the whole map, and
  `-uncapped` lifts the 60 fps cap so the closing line reports the real
  average frame rate. `-renderer gl` runs the same scene through
  Whirlwind's own window and OpenGL renderer instead of raylib.
- `ww gl`: a spinning triangle drawn through Whirlwind's own window and
  OpenGL layer, with no raylib on the drawing path.
- `ww batch`: 20,000 bouncing sprites through Whirlwind's own sprite
  batcher, with text in its built-in font. `-count N` and `-uncapped` work
  as in `swarm`.

## What's in the engine

`src/whirlwind/` holds the engine, one module per system:

- `app`: the window and frame loop, including a fixed-timestep loop that
  blends drawing between simulation steps.
- `clock`: the fixed-timestep clock behind that loop.
- `vmath`: `Vec3`, `Vec4`, `Mat3`, `Mat4` and `Quat` on `std.simd`, with
  projections and a view matrix. `math` keeps 2D helpers on raylib's
  `Vector2`.
- `ecs`: entities with generations, components in packed sparse-set
  stores, and a schedule of systems.
- `sprite`: texture atlases, frame animation, and a canvas for drawing
  atlas images in code.
- `camera` and `tilemap`: a following, zooming 2D camera, and tilemaps
  that draw only what the camera sees.
- `input`: named actions bound to keys, mouse buttons and gamepad controls.
- `audio`: sound effects and music, plus tones generated in code.
- `platform`: a GLFW window with an OpenGL 3.3 core context, input and
  time, and `png` writes frames to disk, both without raylib.
- `gfx`: what scenes draw and read input through. `gfx_raylib` and
  `gfx_gl` are its two backends, raylib and Whirlwind's own renderer, so a
  scene written against `Gfx` runs on either.
- `types` and `keys`: the vectors, rectangles, colors and key codes every
  part shares.

`src/gpu/` is the start of Whirlwind's own renderer: `gl` loads the OpenGL
functions it calls at run time, `shader` compiles GLSL programs, `texture`
uploads images, and `batch` draws sprites, rectangles and text from one
vertex buffer, a draw call per texture. `font8x8` holds the built-in font,
public domain 8 by 8 glyphs.
`src/glfw/` and `src/raylib/` hold the C library bindings.

## License

MIT, see [LICENSE](LICENSE).
