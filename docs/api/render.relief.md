<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.relief

How a map in relief is seen: the picture `world/relief` made of a world,
up on the GPU, and the view of it a frame's drawn with. `Gfx.relief`
draws it.

## RELIEF_FLOATS

```fun
pub const num RELIEF_FLOATS = 32;
```

The floats a view is told its shader in.

## Relief

```fun
pub compound Relief {
  Tex2D picture;
  f32   x0;
  f32   z0;
  f32   cell;
  num   nx;
  num   nz;
  f32   lowest;
  f32   span;
}
```

A map's picture on the GPU, and what of the world it covers: its corner,
how wide a cell is, how many there are, and its lowest height with the
metres over that.

## ReliefView

```fun
pub compound ReliefView {
  Rectangle at;
  Vec3      eye;
  // Turned right of north, and tipped down, in radians.
  f32       yaw;
  f32       tilt;
  // How tall it sees, in radians.
  f32       fov;
  // Whether it's drawn as a disc.
  flag      round;
  // The way to the sun or the moon, and how far night has come.
  Vec3      sun;
  f32       night;
  // The height snow lies down to, and how far leaves have turned.
  f32       snow_line;
  f32       turned;
  // The seconds its water's run for.
  f32       seconds;
  // How much of it's there, and the rays a side of each pixel is seen by.
  f32       share;
  num       rays;
}
```

A map as it's seen: over which part of the window, from where, which way
and how wide, in what light and season.

### ReliefView.forward

```fun
pub forward() Vec3
```

### ReliefView.right

```fun
pub right() Vec3
```

### ReliefView.look_at

```fun
pub look_at(Vec3 middle, f32 away)
```

Has it look at `middle` from `away` metres.

### ReliefView.place

```fun
pub place(Vec3 p) OnMap
```

Where `p` is seen.

### ReliefView.under

```fun
pub under(f32 x, f32 y, f32 level) Vec3
```

Where what's seen at `x`, `y` of the window is at height `level`, or
the eye itself where that looks over it.

### ReliefView.store

```fun
pub store(Relief* land, f32 width, f32 height, f32* out)
```

What its shader's told of it and of `land`, over a window `width` by
`height`, `RELIEF_FLOATS` into `out`.

## OnMap

```fun
pub compound OnMap {
  f32 x;
  f32 y;
  f32 away;
}
```

Where a place on a map is in the window, and how far off it's seen from,
less than 0 behind.
