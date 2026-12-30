<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# world.heights

The height of a land built on a grid, read back from its mesh, for what
stands on it or flies over it.

## LandHeights

```fun
pub compound LandHeights {
  Vec<f32> at;
  f32      x0;
  f32      z0;
  f32      step;
  num      nx;
  num      nz;
}
```

The land's height on a grid, read from its mesh, which lays its
vertices on one: `step` metres apart from (`x0`, `z0`), `nx` by `nz`.

### LandHeights.sample

```fun
pub sample(f32 x, f32 z) f32
```

The land's height at (`x`, `z`), between its grid's points; 0 off it.

### LandHeights.covers

```fun
pub covers(f32 x, f32 z) flag
```

Whether there's land at (`x`, `z`), all of its grid's points round it
there: not off its edges, nor in or beside a hole.

### LandHeights.raise_by

```fun
pub raise_by(Model* over)
```

Raises it to the top of model `over` wherever that's higher, its
triangles on no grid of their own: a cliff's rock standing over turf.

### LandHeights.free

```fun
pub free()
```

## heights_of

```fun
pub fun heights_of(Model* land, f32 x0, f32 z0, f32 step, num nx, num nz) LandHeights
```

The heights of the land model `land`, its vertices on a grid `step`
apart from (`x0`, `z0`), `nx` by `nz` points.
