<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.batchtest

The `ww batch` scene: thousands of sprites bouncing around the window,
drawn by Whirlwind's own sprite batcher with text in its own font. It
proves textures, the batcher and text all work.

## BatchStats

```fun
pub compound BatchStats {
  // Frames drawn, or -1 when no window could open.
  num frames;
  f64 seconds;
  num sprites;
  num draw_calls;
  str error;
}
```

What `run_batch` reports back.

## run_batch

```fun
pub fun run_batch(num count, num frames, flag uncapped, str shot) BatchStats
```

Bounces `count` sprites for `frames` frames, or until the window closes
when `frames` is 0. `uncapped` turns vsync off to measure; a non-empty
`shot` saves the last frame.
