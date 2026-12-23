<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.gltest

The `ww gl` scene: a spinning triangle drawn through Whirlwind's own
platform layer and OpenGL loader. It proves a window, a 3.3 core
context, the loader, a shader and a vertex buffer all work on this
machine.

## GlStats

```fun
pub compound GlStats {
  // Frames drawn, or -1 when no window could open.
  num frames;
  str renderer;
  str version;
  // Set when something failed after the window opened.
  str error;
}
```

What `run_gl` reports back.

## save_frame

```fun
pub fun save_frame(Window* w, str path) flag
```

Reads the frame just drawn and writes it to `path` as a PNG.

## run_gl

```fun
pub fun run_gl(num frames, str shot) GlStats
```

Opens a window and spins a triangle for `frames` frames, or until the
window closes when `frames` is 0, saving the last frame to `shot` when
it isn't empty.
