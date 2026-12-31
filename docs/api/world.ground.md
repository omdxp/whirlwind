<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# world.ground

The ground of a large world in a physics world: each cell's heights,
as a heightfield, kept only around wherever players are. A server
streams it around every player at once, a client around its own; how
far it reaches is set apart from how far anything is drawn, since a
body only ever touches the ground near it. Heights are worked out on
worker threads; bodies come and go on the thread that updates.

## GroundStreamer

```fun
pub compound GroundStreamer {
  Terrain*       terrain;
  PhysicsEngine* physics;
  JobSystem*     workers;
  CellStreamer   streamer;
  // Quads a side of each cell's heightfield.
  num            quads;
  GroundCell*    cells;
  HeightsDone*   arrived;
  // Cells whose ground is a body now.
  num            ready_count;
}
```

### GroundStreamer.update

```fun
pub update(Vec<CellViewer>* viewers)
```

Loads the ground around `viewers` and frees what's far from all of
them: freed cells' bodies go at once; loaded ones become bodies as
their heights arrive, a few an update.

### GroundStreamer.ready_at

```fun
pub ready_at(f32 x, f32 z) flag
```

True when the ground under (`x`, `z`) is in the physics world, so a
body standing there won't fall through it.

### GroundStreamer.wait

```fun
pub wait()
```

Waits for the heights being worked out, so the next update makes
bodies of them: for a run that must go the same way every time, as a
test or a replay, rather than as fast as the workers manage.

### GroundStreamer.ready_cells

```fun
pub ready_cells() num
```

Cells whose ground is in the physics world.

### GroundStreamer.free

```fun
pub free()
```

Waits for heights still being worked out and takes every body out.

## ground_streamer

```fun
pub fun ground_streamer(
  Terrain*       terrain,
  CellGrid       grid,
  f32            radius,
  num            quads,
  PhysicsEngine* physics,
  JobSystem*     workers
) GroundStreamer
```

Ground for `terrain`, cut by `grid`, kept within `radius` metres of
players in `physics`, each cell's heightfield `quads` quads a side,
its heights worked out on `workers`. `terrain` and `physics` must
outlive it.
