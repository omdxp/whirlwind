<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.haptics

What's felt through a gamepad: thuds that die away, a hum under them for
as long as something works, and triggers that push back. Everything asked
for in a frame is felt together, and only while a gamepad's being played
with.

## Haptics

```fun
pub compound Haptics {
  // What's left of the last thud, 0 to 1, how fast it goes, a second, and
  // how sharp it is: all heavy at 0, all buzz at 1.
  f32  thud;
  f32  dies;
  f32  sharp;
  // The hum asked for this frame, the heavy motor's and the light one's.
  f32  low;
  f32  high;
  // How hard the triggers were asked to push back this frame, and do.
  f32  left;
  f32  right;
  f32  left_is;
  f32  right_is;
  // Which gamepad was told last, -1 for none, whether it's shaking, and
  // the seconds until it's told again.
  num  pad;
  flag shaking;
  f32  next;
}
```

### Haptics.strike

```fun
pub strike(f32 hard, f32 seconds, f32 sharp)
```

Something struck `hard`, from 0 to 1, gone in `seconds`: `sharp` from
0, a thud, to 1, a click. A lighter one leaves a harder one be.

### Haptics.hum

```fun
pub hum(f32 low, f32 high)
```

Hums for this frame, `low` deep and `high` a buzz, with whatever else
hums.

### Haptics.push_back

```fun
pub push_back(Input* in, str action, f32 hard)
```

Has the trigger that works `action` push back this frame, from 0,
loose, to 1, stiff; nothing where it's worked by anything else.

### Haptics.step

```fun
pub step(Gfx g, Input* in, f32 dt)
```

Has `g`'s gamepad do what was asked for this frame of `dt` seconds;
call it once a frame, after everything's asked.

### Haptics.rest

```fun
pub rest(Gfx g)
```

Leaves the gamepad still and its triggers loose, as when the game's
paused.

## haptics

```fun
pub fun haptics() Haptics
```
