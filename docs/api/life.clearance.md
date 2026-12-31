<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# life.clearance

Where there's room to stand: a map of a stretch of ground, each cell
holding how far it is from the nearest thing in the way, below 0 within
one. Anyone walking there is kept a body's width off walls, steps and
stalls whatever else moves them, at the cost of one lookup.

## Clearance

```fun
pub compound Clearance {
  // The corner of its first cell, the smallest x and z, and how wide its
  // cells are, in metres.
  f32      x0;
  f32      z0;
  f32      cell;
  num      wide;
  num      deep;
  // A row of cells along x to each step along z.
  Vec<f32> room;
}
```

### Clearance.at

```fun
pub at(Vec3 at) f32
```

How far `at` is from what's in the way, in metres, below 0 within it;
off the map there's nothing in the way.

### Clearance.way_out

```fun
pub way_out(Vec3 at) Vec3
```

The way from `at` to clearer ground, or no way where it's as clear all
round.

### Clearance.keep_out

```fun
pub keep_out(Vec3 at, f32 room) Vec3
```

`at`, moved by as little as leaves `room` metres round it, or as much
of that as there is.

### Clearance.free

```fun
pub free()
```

## clearance_load

```fun
pub fun clearance_load(str path, f32 x0, f32 z0, f32 cell) Result<Clearance, str>
```

The map in the grey picture at `path`, its first pixel's corner at
`x0`, `z0` and its pixels `cell` metres across.

## clearance_new

```fun
pub fun clearance_new(f32 x0, f32 z0, f32 cell, num wide, num deep) Clearance
```

Ground all clear, for its cells to be set.
