<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# audio.rainfall

Rain heard by what it falls on: open water seethes, paving patters,
leaves hush and canvas drums, each as loud as the listener is near it,
over a soft wash of all of it from far off. A scene says where each lies
(`RainHeard.falls_on`), gives each a loop held by its audio, and calls
`step` every frame.

## RainOn

```fun
pub enum RainOn {
  Water,
  Paving,
  Leaves,
  Canvas
}
```

What rain falls on.

## RainHeard

```fun
pub compound RainHeard {
  Vec<RainPlace>[KINDS] places;
  // Each kind's held voice, or -1, and the far wash's.
  num[KINDS]            voices;
  num                   wash;
  // How near each is, 0 to 1: as last looked, and as heard.
  f32[KINDS]            near;
  f32[KINDS]            heard;
  num                   frame;
}
```

### RainHeard.free

```fun
pub free()
```

### RainHeard.falls_on

```fun
pub falls_on(RainOn what, Vec3 at, f32 radius)
```

Rain falls on `what` over a disc `radius` metres wide round `at`.

### RainHeard.sounds

```fun
pub sounds(Audio* au, RainOn what, Sound s)
```

Hears rain on `what` as `s`, a loop.

### RainHeard.sounds_far

```fun
pub sounds_far(Audio* au, Sound s)
```

Hears all of it from far off as `s`, a loop.

### RainHeard.nearness

```fun
pub nearness(RainOn what, Vec3 ear) f32
```

How near `ear` is to rain falling on `what`, from 0 to 1.

### RainHeard.step

```fun
pub step(Audio* au, f32 dt, f32 rain, Vec3 ear, f32 sunk)
```

Moves what's heard on `dt` seconds, rain falling as hard as `rain`
from 0 to 1, heard at `ear`, `sunk` from 0 to 1 under water: only what
falls on the water is heard there.

## rain_heard

```fun
pub fun rain_heard() RainHeard
```

## rain_nearness

```fun
pub fun rain_nearness(Vec3 ear, Vec3 at, f32 radius, f32 carries) f32
```

How loud rain falling on a disc `radius` wide round `at` is from `ear`,
1 upon it, half that `carries` metres off.
