<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.gi

The `ww gi` scene: a room lit through a gap in its roof, its left wall
red and its right wall green, the sun falling on a white floor. With
light probes on, the floor's light bounces onto the walls, the walls'
colours onto the floor and the white blocks between them; with them
off, only the sky lights what the sun doesn't. With fog, the sunlight
through the gap shows as shafts in the air.

## GiStats

```fun
pub compound GiStats {
  // Frames drawn, or `NO_WINDOW` when no window or GPU could be had.
  num frames;
  f64 seconds;
  str error;
}
```

## run_gi

```fun
pub fun run_gi(
  num frames,
  flag uncapped,
  str shot,
  f32 spacing,
  flag profile,
  flag fog,
  flag reference
) GiStats
```

Runs the room for `frames` frames, or until the window closes when
`frames` is 0, lit by light probes `spacing` metres apart, or by the
sky alone when `spacing` is 0. WASD and the arrows fly the camera.
`profile` prints each render pass's average time on the GPU at the end.
`fog` fills the room with a thin, even fog. `reference` path traces the
room rather than drawing it, the light the probes stand in for.
