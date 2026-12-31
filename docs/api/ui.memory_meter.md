<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ui.memory_meter

Bars for how full the GPU's memory and the machine's are: what the game
holds, what everything else does and what's left, looked at again a few
times a second, so changing how a game's drawn shows what it takes.

## MemoryMeter

```fun
pub compound MemoryMeter {
  // As they're shown, and as they were last found.
  MemoryUse gpu;
  MemoryUse machine;
  MemoryUse gpu_now;
  MemoryUse machine_now;
  // What the game held of each when it was opened.
  f32       gpu_was;
  f32       machine_was;
  f32       looks_in;
}
```

### MemoryMeter.open

```fun
pub open(Gfx g)
```

Looks afresh, what's held from here on told apart from what was.

### MemoryMeter.draw

```fun
pub draw(Gfx g, f32 x, f32 y, f32 wide, f32 size, Color accent, f32 add, f32 dt) f32
```

Draws them from (`x`, `y`) `wide` across, written `size` tall and filled
with `accent`, `dt` seconds on, the GPU's as it'll be with `add` more
megabytes held, or less, from the next start. Returns how tall that is.

## memory_meter

```fun
pub fun memory_meter() MemoryMeter
```
