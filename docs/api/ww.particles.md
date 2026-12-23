<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.particles

The `ww particles` scene: particles that live on the GPU, moved by a
compute shader and drawn with an indirect draw whose count the GPU
writes itself. Vulkan only, since that is where Whirlwind has compute.

## ParticleStats

```fun
pub compound ParticleStats {
  // Frames drawn, or `NO_WINDOW` when no window or GPU could be had.
  num frames;
  f64 seconds;
  num particles;
  str error;
}
```

What `run_particles` reports back.

## run_particles

```fun
pub fun run_particles(num count, num frames, flag uncapped, str shot) ParticleStats
```

Runs `count` particles for `frames` frames, or until the window closes
when `frames` is 0. `uncapped` turns vsync off to measure; a non-empty
`shot` saves the last frame.
