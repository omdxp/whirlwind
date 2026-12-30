<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.lorenz

Lorenz's attractor, Whirlwind's emblem: air warmed from below, boiled
down to three numbers that never come round to where they've been, and
drawn as a line it's a butterfly, whose wings stir up all that follows.
Here's the line itself, seen from the side its wings make a W, as a
ribbon to stand in a world and as a picture.

## EMBLEM_FROM

```fun
pub const f32 EMBLEM_FROM = 19;
```

The emblem: which seconds of the line it is, how thick its line is at
its nearest and farthest, in shares of its height, and its colours there.

## EMBLEM_TO

```fun
pub const f32 EMBLEM_TO = 40;
```

## lorenz_line

```fun
pub fun lorenz_line(f32 seconds) Vec<Vec3>
```

The first `seconds` of the line, a point each step of it.

## butterfly

```fun
pub fun butterfly(f32 from = EMBLEM_FROM, f32 to = EMBLEM_TO) Vec<Vec3>
```

The line from `from` seconds along it to `to` as the emblem has it: a
butterfly a height of 1 from its foot at y 0, its body along x 0, seen
from +z.

## nearness

```fun
pub fun nearness(Vec3 p) f32
```

How near `p` of a butterfly is, from 0 at the back to 1.

## ribbon

```fun
pub fun ribbon(Vec<Vec3>* line, num from, num to, f32 wide) MeshData
```

Points `from` to `to` of `line` as a ribbon facing +z, `wide` across at
its nearest and half that farthest off, so a line drawn flat still
shows which of its turns lie over which.

## emblem

```fun
pub fun emblem(num size, f32 from = EMBLEM_FROM, f32 to = EMBLEM_TO) Image
```

The emblem as a picture `size` across on nothing at all, to lie on
light and dark alike.
