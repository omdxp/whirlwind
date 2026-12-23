<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.noise

Smooth noise for making terrain and the like: gradient noise in two
dimensions, the same value for the same seed and point on every
machine, and fractal sums of it, octave over octave.

## noise2

```fun
pub fun noise2(f32 x, f32 y, num seed) f32
```

Gradient noise at (`x`, `y`) under `seed`, between about -1 and 1.

## fractal2

```fun
pub fun fractal2(f32 x, f32 y, num seed, num octaves) f32
```

`octaves` of noise summed, each twice as fine and half as strong as the
one before, scaled back to about -1 to 1.
