<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# core.app

The frame loop: a fixed-timestep loop over any `Gfx` backend.

## NO_WINDOW

```fun
pub const num NO_WINDOW = -1;
```

Returned by a scene when no window could be opened, as on a machine with
no display or no usable GPU.

## NO_FEATURE

```fun
pub const num NO_FEATURE = -2;
```

Returned by a scene when the GPU lacks what it needs, as path tracing
needs ray queries.

## loop_gfx

```fun
pub fun loop_gfx(
  Gfx               g,
  Color             background,
  num               max_frames,
  str               screenshot,
  f32               hz,
  closure(f32) void fixed_update,
  closure(f32) void draw
) num
```

The fixed-step loop on any `Gfx` backend: frames run until the window
closes or `max_frames` have drawn, and `screenshot`, when not empty,
saves the last of them. `fixed_update` runs zero or more times a frame
with steps of `1 / hz` seconds, then `draw` runs with how far the frame
falls between the last step and the next, from 0 to 1. A recording stops
it once it has what it was asked for. Returns how many frames ran. Each frame is profiled, when the profiler is on, in zones
for starting it, the steps, drawing and showing it.
