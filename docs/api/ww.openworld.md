<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.openworld

The `ww openworld` scene: rolling ground 4 km across, cut into cells
streamed in and out around the camera as it flies over, each cell its
own tile of ground and its own scatter of boulders, all copies of one
virtual mesh. Nothing loads up front but the boulder and the coarse
ground; cells are built on worker threads and only uploaded on the one
drawing, so a crossing never stops for a loading screen. With `-walk` a
character crosses it on foot, the ground near it streamed into the
physics world as heightfields apart from what's drawn, and cells stream
around it instead of the flying camera.

## OpenWorldStats

```fun
pub compound OpenWorldStats {
  // Frames drawn, or `NO_WINDOW` when no window or GPU could be had.
  num frames;
  f64 seconds;
  // The longest frame after the first second, in milliseconds, and how
  // many of those frames took longer than a 30th of a second.
  f64 worst_ms;
  num slow;
  // Cells loaded and freed over the run.
  num loads;
  num unloads;
  // How far the camera went.
  f32 travelled;
  // Walking: the lowest the walker's feet got below the ground, in
  // metres, 0 when they never did, and the share of steps it stood on it.
  f32 sank;
  f32 grounded;
  str error;
}
```

## run_openworld

```fun
pub fun run_openworld(
  num frames,
  flag uncapped,
  str shot,
  f32 speed,
  f32 radius,
  flag walk,
  flag antialiased,
  f32 scale,
  str cooked,
  flag profile
) OpenWorldStats
```

Runs the world for `frames` frames, or until the window closes when
`frames` is 0, the camera flying corner to corner at `speed` metres a
second until a key takes over, cells loaded within `radius` metres of
it. With `walk`, a character walks the ground at `speed` instead,
WASD steering it once pressed, and the camera follows. `antialiased`
blends each frame with the ones before it, building up the world drawn
at `scale` of the window's size. `cooked` streams
the boulder from that cooked file, cooking it there first when it
doesn't exist.
