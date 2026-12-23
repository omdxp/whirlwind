<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.profile_overlay

The profiler drawn over a frame: a graph of the frames kept, how long
they took against the time a frame has at 60 and at 30 a second, the
slowest zones on the CPU, the slowest passes on the GPU, and what the
network carries.

## profile_overlay

```fun
pub fun profile_overlay(Gfx g, Profiler* p)
```

Draws what `p` has kept at the top right of `g`'s screen.
