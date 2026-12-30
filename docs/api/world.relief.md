<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# world.relief

A world laid out as a map in relief: over a grid, the height of the
ground, the height of whatever stands on it, what that is and its colour,
taken from the models the world's built of. `pixels` puts all of it in one
picture, which `Gfx.relief` draws as a model of the world seen from any
side.

## ReliefKind

```fun
pub enum ReliefKind {
  Ground  = 0,
  Paved   = 1,
  Built   = 2,
  // A tree that keeps its needles, and one whose leaves turn.
  Needles = 3,
  Leaves  = 4,
  Water   = 5,
}
```

What a cell of the map is, by the number its shader knows it by.

## RELIEF_SQUARE

```fun
pub const num RELIEF_SQUARE = 16;
```

Cells along a side of the squares the map keeps the highest point of, so
what looks across it can pass over them at once.

## RELIEF_SPAN

```fun
pub const f32 RELIEF_SPAN   = 512;
```

The metres its heights go over, from its lowest.

## ReliefMap

```fun
pub compound ReliefMap {
  // Its corner, how wide a cell is and how many there are.
  f32      x0;
  f32      z0;
  f32      cell;
  num      nx;
  num      nz;
  // The height its span starts from.
  f32      lowest;
  Vec<f32> ground;
  // How far what stands in each cell comes over the ground, 0 for nothing.
  Vec<f32> over;
  Vec<u8>  kind;
  // Each cell's colour, three bytes as they're shown.
  Vec<u8>  color;
}
```

### ReliefMap.lay

```fun
pub lay(LandHeights* land, f32 water)
```

Lays `land` over it, all of it under `water` water. Where the land has
a hole for something to stand in, it goes straight across.

### ReliefMap.build

```fun
pub build(Model* m, Mat4 world)
```

Puts `m` on it as it's placed by `world`: what's near the ground paves
it, and what's over it is built there.

### ReliefMap.grow

```fun
pub grow(Vec3 at, f32 tall, f32 wide, flag needles)
```

Grows a tree at `at`, `tall` metres and `wide` from its trunk to its
furthest twigs: a cone where it keeps its needles, else round.

### ReliefMap.pixels

```fun
pub pixels() Vec<u8>
```

All of it as one picture, `relief_across` by `relief_down` RGBA pixels:
each cell's colour and kind; beside them, 16 bits each, its ground's
height and how far what's there comes over it; and under them the
highest point of each square.

### ReliefMap.free

```fun
pub free()
```

## relief_map

```fun
pub fun relief_map(f32 x0, f32 z0, f32 cell, num nx, num nz, f32 lowest) ReliefMap
```

## relief_across

```fun
pub fun relief_across(num nx) num
```

The pixels across and down of the picture a map `nx` by `nz` makes: the
cells' colours and kinds beside their heights, and the squares under them.

## relief_down

```fun
pub fun relief_down(num nz) num
```

## relief_read

```fun
pub fun relief_read(str path, num nx, num nz) Option<Image>
```

The picture kept at `path`, if it's one of a map `nx` by `nz`.
