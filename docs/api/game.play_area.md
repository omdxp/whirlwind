<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.play_area

The part of a world a game is played in: a rounded rectangle on the
ground and a ceiling over it. Whoever leaves it is given some seconds to
come back and is then brought back, with no wall anywhere to bump into.

## PlayArea

```fun
pub compound PlayArea {
  Vec3 middle;
  // How far it reaches from there along x and along z, and how round its
  // corners are.
  f32  half_x;
  f32  half_z;
  f32  corner;
  // The height it ends at.
  f32  ceiling;
  // How far inside its edge being near it starts to tell, in metres.
  f32  near;
  // The seconds there are to come back in.
  f32  grace;
}
```

### PlayArea.past

```fun
pub past(Vec3 at) f32
```

How far `at` is past its edge, less than 0 inside.

### PlayArea.way_back

```fun
pub way_back(Vec3 at) Vec3
```

Which way back into it is from `at`, of length 1: along the ground
toward its middle, and down from over it.

## Bounds

```fun
pub compound Bounds {
  PlayArea area;
  // Whether they're out of it, and the seconds left to come back in.
  flag     out;
  f32      left;
  // Whether they've run out, till they're well inside again.
  flag     returning;
  // How far gone they are: 0 well inside, rising toward the edge and on
  // past it as the seconds run out, to 1.
  f32      lost;
}
```

Somebody in a play area: how long they've left, and whether they're
being brought back.

### Bounds.step

```fun
pub step(Vec3 at, f32 dt)
```

They're at `at`, `dt` seconds on.

## bounds_of

```fun
pub fun bounds_of(PlayArea area) Bounds
```
