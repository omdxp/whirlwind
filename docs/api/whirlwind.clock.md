<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.clock

A fixed-timestep clock. Simulation advances in equal steps however fast
frames arrive, and drawing blends the last two steps by `alpha` so motion
stays smooth on any display rate.

## FixedStep

```fun
pub compound FixedStep {
  // Seconds per simulation step.
  f32 step;
  // Time not yet simulated, always below one step after `advance`.
  f32 pending;
  // The most steps one frame may run, so a long stall (a breakpoint, a
  // window drag) doesn't make the next frame try to catch up all at once.
  num max_steps;
  // Every step run so far.
  num total_steps;
}
```

Splits frame time into fixed simulation steps.

### FixedStep.advance

```fun
pub advance(f32 frame_seconds) num
```

Adds a frame's elapsed seconds and returns how many steps to run now.
Time beyond `max_steps` steps is dropped.

### FixedStep.alpha

```fun
pub alpha() f32
```

How far between the previous step and the next one this frame falls,
from 0 to 1.

## fixed_step

```fun
pub fun fixed_step(f32 hz) FixedStep
```

A clock running `hz` steps a second.
