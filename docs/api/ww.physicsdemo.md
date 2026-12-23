<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.physicsdemo

`ww physics`: a pyramid of crates on the ground and balls raining on it,
simulated on the build's physics engine and drawn on Vulkan.

## PhysicsStats

```fun
pub compound PhysicsStats {
  num frames;
  f64 seconds;
  num bodies;
  num awake;
  str engine;
  str error;
}
```

## run_physics

```fun
pub fun run_physics(num frames, flag uncapped, str shot, num balls) PhysicsStats
```

Runs the scene with `balls` balls falling, one every two steps.
