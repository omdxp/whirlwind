<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.dense

The `ww dense` scene: a field of boulders, each a copy of one finely
detailed virtual mesh, drawn through virtualized geometry. Each frame
the GPU picks, for every part of every copy, the coarsest clusters
that still look right from where the camera is, so far boulders cost a
handful of triangles and near ones their full detail. The camera
sweeps low over the field until a movement key is pressed, then flies:
WASD to move, Q and E down and up, the arrows to turn, shift to hurry.

## DenseStats

```fun
pub compound DenseStats {
  // Frames drawn, or `NO_WINDOW` when no window or GPU could be had.
  num frames;
  f64 seconds;
  num copies;
  // Triangles in one boulder at full detail, and clusters picked in the
  // last frame read back.
  num triangles;
  num clusters;
  num shadow_clusters;
  str error;
}
```

What `run_dense` reports back.

## boulder_pages

```fun
pub fun boulder_pages(num rings, str cooked) Result<VirtualPages, Error>
```

The boulder of `rings` rings cut into pages: built here, or, with a
non-empty `cooked`, opened from that file to be read as it's needed,
built and saved there first when it isn't one yet, or one this build
can't read.

## run_dense

```fun
pub fun run_dense(
  num frames,
  flag uncapped,
  str shot,
  num side,
  num rings,
  flag occlusion,
  flag antialiased,
  f32 scale,
  num budget_mb,
  str cooked,
  flag profile
) DenseStats
```

Runs the field, `side` boulders a side, for `frames` frames, or until
the window closes when `frames` is 0, the boulder `rings` rings fine.
`occlusion` leaves out what's hidden behind nearer boulders, and
`antialiased` blends each frame with the ones before it, building up
the world drawn at `scale` of the window's size; a
`budget_mb` above zero keeps at most that many megabytes of the
boulder's triangles loaded. A non-empty `cooked` streams the boulder
from that cooked file, cooking it there first when it doesn't exist.
`profile` prints each render pass's average time on the GPU at the end.
`uncapped` turns vsync off to measure; a non-empty `shot` saves the
last frame.
