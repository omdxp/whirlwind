<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# world.river

A river to simulate: the bed it runs over, on a grid fixed in the world,
with whatever stands in the water raised out of it, the way it runs, and
where spray rises. What draws it (`Scene3D.river`) moves the water over
this by the physics of shallow water, so the current parts round piers
and stones by itself.

## HULL_WIDTHS

```fun
pub const num HULL_WIDTHS = 8;
```

How many half widths tell a hull's outline at the water.

## RiverBed

```fun
pub compound RiverBed {
  // The grid's corner, its cell in metres, and its cells across x and z.
  // The river runs in across one z end and out across the other.
  f32      x;
  f32      z;
  f32      cell;
  num      nx;
  num      nz;
  // The water's height at rest, and how fast it runs, metres a second.
  f32      level;
  f32      speed;
  // Four numbers a cell: the bed's height, the way the river runs there
  // along x and z, and how freely, 1 where nothing slows it.
  Vec<f32> cells;
  // Where spray rises: x and z, how wide, and how hard.
  Vec<f32> spray;
}
```

### RiverBed.middle

```fun
pub middle(num i, num k) Vec3
```

The middle of cell `i`, `k`.

### RiverBed.height

```fun
pub height(num i, num k) f32
```

### RiverBed.height_at

```fun
pub height_at(f32 x, f32 z) f32
```

The bed's height, or that of what stands in the water, at (`x`, `z`);
off the grid, at its nearest edge.

### RiverBed.shape_by

```fun
pub shape_by(closure(Vec3) f32 height)
```

Shapes the bed: each cell's height is what `height` gives at its
middle.

### RiverBed.stand_by

```fun
pub stand_by(closure(Vec3) flag inside)
```

Stands whatever `inside` holds true for in the water, up out of it.

### RiverBed.stone

```fun
pub stone(Vec3 at, f32 radius, f32 rise)
```

A stone at `at`, `radius` across half of it and its top `rise` over
the water (under it below 0), rounded off to the bed.

### RiverBed.run_along

```fun
pub run_along(Vec<Vec3>* points, f32 half)
```

Turns the current along the course `points`, downstream, slower toward
the banks: `half` metres from its middle it runs at a third.

### RiverBed.sprays

```fun
pub sprays(f32 x, f32 z, f32 wide, f32 hard)
```

Spray rises within `wide` metres of (`x`, `z`), `hard` times as much as
usual.

### RiverBed.free

```fun
pub free()
```

## river_bed

```fun
pub fun river_bed(f32 x, f32 z, num nx, num nz, f32 cell, f32 level, f32 speed, f32 depth) RiverBed
```

A bed `nx` by `nz` cells of `cell` metres from (`x`, `z`), flat
`depth` under water standing at `level`, running along +z at `speed`.
