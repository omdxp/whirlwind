<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.map

A game's map, a model of its world in relief: small in a corner of the
screen, turning with whoever's playing, and a page of its own to look
round, where places are named and one can be marked to head for.

## MapSky

```fun
pub compound MapSky {
  // The way to the sun, or the moon.
  Vec3 sun;
  f32  night;
  f32  snow_line;
  f32  turned;
  f32  seconds;
}
```

The light and season it's seen in.

## MapFocus

```fun
pub compound MapFocus {
  Vec3 at;
  f32  yaw;
}
```

Whoever's playing: where they are, and which way they face, in radians
right of north.

## GameMap

```fun
pub compound GameMap {
  Relief        land;
  // The picture it's drawn from, its heights read back for what's put on it.
  Vec<u8>       pixels;
  Vec<MapPlace> places;
  PlayArea      area;
  MapSky        sky;
  // The page: whether it's up and how far, from 0 to 1, and what it sees.
  flag          open;
  f32           up;
  Vec3          middle;
  f32           away;
  f32           yaw;
  f32           tilt;
  Input         input;
  // Where the mouse was pressed, how far it's been since, and where it was.
  f32           dragged;
  f32           x;
  f32           y;
  flag          held_mouse;
  // Where the player's heading, if they've marked it.
  Option<Vec3>  mark;
  // How the small one's turned, and how far off it's seen from.
  f32           small_yaw;
  f32           small_away;
  flag          settled;
  Tex2D         arrow;
  Tex2D         dot;
  Tex2D         ring;
}
```

### GameMap.add_place

```fun
pub add_place(str name, Vec3 at)
```

Names the place at `at`.

### GameMap.height_at

```fun
pub height_at(f32 x, f32 z) f32
```

How high the top of what's at (`x`, `z`) is, by the nearest cell.

### GameMap.draw_small

```fun
pub draw_small(Gfx g, Rectangle at, MapFocus who, f32 dt)
```

The small one, a disc across `at`'s height, round `who`, whose way is
up, `dt` seconds after the last.

### GameMap.show

```fun
pub show(Gfx g, MapFocus who)
```

Opens the page round `who`.

### GameMap.step

```fun
pub step(Gfx g, MapFocus who, f32 dt) flag
```

The page, `dt` seconds after the last, `who` playing: call it each
frame while it's `open`, after everything's drawn. Returns whether it's
just been closed.

### GameMap.pin

```fun
pub pin(Gfx g, OnMap m, f32 size)
```

A pin stood at `m`.

### GameMap.free

```fun
pub free(Gfx g)
```

## game_map

```fun
pub fun game_map(Gfx g, ReliefMap* m, Vec<u8> pixels, PlayArea area) GameMap
```

A map of what `m` lays out, from its picture `pixels`, which it keeps;
`area` is where it's played, whose edge is marked on it.

## far_off

```fun
pub fun far_off(Vec3 to, Vec3 at) str
```

How far `to` is from `at` over the ground, as it's written; the caller's
to free.
