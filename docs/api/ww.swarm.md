<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.swarm

The `ww swarm` scene: thousands of critters wander a
walled tilemap while the player collects coins. It runs every 2D core
system at once: the fixed-step loop with interpolated drawing, entities
and components, an atlas drawn in code, the camera, the tilemap, input
actions, generated sounds and text.

## SwarmStats

```fun
pub compound SwarmStats {
  num frames;
  f64 seconds;
  num score;
  num critters;
  // Why the swarm couldn't start, when `frames` is `NO_WINDOW`.
  str error;
}
```

What one run measured.

## run_swarm

```fun
pub fun run_swarm(
  num critters,
  f32 zoom,
  num frames,
  flag uncapped,
  str screenshot,
  str gpu,
  num threads
) SwarmStats
```

Runs the swarm with `critters` critters seen at `zoom`, drawn through
backend `gpu`, stepping them on `threads` job threads besides this
one. `frames` above zero stops it after that many frames, `uncapped`
turns vsync off to measure, and a non-empty `screenshot` saves the last
frame.
