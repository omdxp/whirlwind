<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.walk

`ww walk`: a fox walking a level in third person, the level read from a
scene file (assets/scenes/walk.toml: stairs up to a platform, a ramp
down, crates to shove). It looks about standing still, and walks or runs
by how fast it goes. WASD walks, the arrows turn the camera, space jumps.
Left alone, it walks itself round the level. It plays on the engine's
game runtime, so saving the scene file while it runs rebuilds the level
in place. How it moves comes from walkplay.fn; with `-hot` that is
loaded from the library fun.toml builds from it, and `fun build` swaps it
in while the walk runs.

## WalkStats

```fun
pub compound WalkStats {
  num frames;
  f64 seconds;
  // How many of the tour's stops the walker reached on its own, how far
  // it drove, and how many things broke.
  num reached;
  f32 driven;
  num broken;
  Vec3 at;
  str error;
}
```

## run_walk

```fun
pub fun run_walk(RunOptions run, str scene_path, flag hot, flag drive) WalkStats
```

Runs the scene as `run` says, `hot` playing it by the gameplay library,
reloaded when it's rebuilt.
