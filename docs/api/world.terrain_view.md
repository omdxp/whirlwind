<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# world.terrain_view

Drawing a large world's ground: a coarse tile for every cell, built
once, and fine tiles streamed in around viewers, built on worker
threads and uploaded a few a frame, so nothing stops for loading. A
cell may also scatter copies of a virtual mesh over its ground, the
same ones each time it loads.

## TerrainLook

```fun
pub compound TerrainLook {
  // Quads a side of a loaded cell's tile, and of the coarse tile every
  // cell shows until then.
  num       fine_quads;
  num       coarse_quads;
  // How deep the walls round each tile hang, hiding the gaps where a
  // fine tile meets a coarse one.
  f32       skirt;
  Vec3      grass;
  // Copies of `rock` scattered over each loaded cell; none without one.
  flag      has_rock;
  VirtualId rock;
  num       rocks_per_cell;
}
```

How a view draws its ground.

## terrain_look

```fun
pub fun terrain_look() TerrainLook
```

Ground drawn at 64 and 16 quads a cell, green, with no rocks.

## TerrainView

```fun
pub compound TerrainView {
  SceneRenderer* r;
  Terrain*       terrain;
  JobSystem*     workers;
  TerrainLook    look;
  CellStreamer   streamer;
  MeshId*        coarse;
  // Where each cell's middle is, to draw its tile there.
  Mat4*          placed;
  ViewCell*      cells;
  TilesDone*     arrived;
  // Cells loaded and freed so far.
  num            loads;
  num            unloads;
}
```

### TerrainView.update

```fun
pub update(Vec<CellViewer>* viewers)
```

Streams the fine tiles around `viewers`: frees those far from all of
them, starts building those near, and uploads a few that are built.

### TerrainView.draw

```fun
pub draw()
```

Queues every cell's ground, fine where loaded and coarse elsewhere,
and the rocks of loaded cells.

### TerrainView.loaded

```fun
pub loaded() num
```

Cells drawn fine now.

### TerrainView.free

```fun
pub free()
```

Waits for tiles still building, then frees everything, the view too.

## terrain_view

```fun
pub fun terrain_view(
  SceneRenderer* r,
  Terrain*       terrain,
  CellGrid       grid,
  f32            radius,
  JobSystem*     workers,
  TerrainLook    look
) Result<TerrainView*, str>
```

A view of `terrain`'s ground cut by `grid`, drawn through `r`, cells
loaded fine within `radius` metres of viewers, built on `workers`. The
coarse tiles are built here, across the workers, and uploaded before
it returns. `r`, `terrain` and `workers` must outlive it.
