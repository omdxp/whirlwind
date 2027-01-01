<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# geometry.movers

What's solid and on the move: cars, people, boats, each a box with its
edges rounded off, at any turn, put in afresh as they go. For what
`Solids` can't hold, as that's laid out once and stays.

## MovingBox

```fun
pub compound MovingBox {
  Vec3 at;
  Quat turned;
  Vec3 half;
  f32  round;
  // Metres a second.
  Vec3 velocity;
}
```

A box reaching `half` each way from `at`, turned by `turned` and grown by
`round`: with no `half` but its height it's a pill, as a person is.

### MovingBox.off

```fun
pub off(Vec3 p, Vec3* out) f32
```

How far `p` is from its surface, less than 0 inside, and the way `out`
of it from there.

## upright

```fun
pub fun upright(Vec3 foot, f32 radius, f32 height, Vec3 velocity) MovingBox
```

Someone standing at `foot`, `height` tall and `radius` round.

## boxed

```fun
pub fun boxed(Vec3 lo, Vec3 hi, f32 round, Vec3 at, Quat turned, Vec3 velocity) MovingBox
```

The box from `lo` to `hi` of something standing at `at` and turned by
`turned`, its edges rounded by `round`.

## Movers

```fun
pub compound Movers {
  Vec<MovingBox> all;
}
```

### Movers.clear

```fun
pub clear()
```

Forgets them all, for where they are next to be put in.

### Movers.add

```fun
pub add(MovingBox m)
```

### Movers.clear_of

```fun
pub clear_of(Vec3 at, f32 within) f32
```

How far `at` is from the nearest of them, 0 inside one, or `within`
where none's as near as that.

### Movers.push_out

```fun
pub push_out(Vec3 at, f32 radius, Vec3* away, Vec3* carried) Vec3
```

Where something round, `radius` across its half, ends up for being at
`at`: moved out of whatever it's in. `away` is which way that was, of
length 1, or nothing where it touched nothing, and `carried` how fast
what it touched is going.

### Movers.free

```fun
pub free()
```

## movers_new

```fun
pub fun movers_new() Movers
```
