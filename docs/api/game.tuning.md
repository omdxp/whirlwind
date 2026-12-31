<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.tuning

What a machine's given to draw before its player says: how good a
picture for the GPU it has, and how much of the window is drawn, less
where frames come late and more where there's time to spare.

## Preset

```fun
pub enum Preset {
  Low    = 0,
  Medium = 1,
  High   = 2,
  Ultra  = 3,
}
```

The presets, by their places among `options`' own.

## preset_for

```fun
pub fun preset_for(Gpu g) Preset
```

The preset a machine with `g` starts from.

## textures_for

```fun
pub fun textures_for(Gpu g) num
```

How large a machine with `g` begins with its textures: by their place
among those `options` offers, the largest last.

## Governor

```fun
pub compound Governor {
  // Which of the shares is drawn.
  num at;
  // The frames timed so far: how many, the seconds they and the GPU took,
  // and those since anything last changed.
  num frames;
  f32 took;
  f32 worked;
  f32 since;
  // How many times running there's been time to spare.
  num spared;
  // How many times running frames came late with a coarse picture.
  num strains;
  // The window's rows.
  f32 rows;
}
```

Keeps a frame rate by drawing more or less of the window.

### Governor.share

```fun
pub share() f32
```

### Governor.strained

```fun
pub strained() flag
```

Whether frames go on coming late though the picture's coarse already.

### Governor.step

```fun
pub step(f32 frame, f32 gpu, f32 rate) flag
```

Takes in a frame that took `frame` seconds, the GPU `gpu` of them, 0
when that isn't known, where there should be `rate` a second. Returns
whether frames come late.

## governor

```fun
pub fun governor(f32 rows, f32 most) Governor
```

One beginning with as much of a window `rows` tall as makes `most` rows.
