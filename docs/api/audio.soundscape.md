<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# audio.soundscape

Sounds made in code, as the things that make them do, so a scene needs
no recordings: wind breathing through a place in gusts, a river
rushing with drops bubbling through it, a town's distant hum, an
engine's firing note and its harmonics, tyres rolling on the road,
footsteps of heel and toe, and birdsong swept through its notes. Each
is mono 16-bit at `TONE_RATE`, the loops ending where they begin.

## wind_loop

```fun
pub fun wind_loop(f32 seconds) Vec<i16>
```

Wind: pink noise, louder and brighter in slow gusts.

## river_loop

```fun
pub fun river_loop(f32 seconds) Vec<i16>
```

A river: broad rushing noise, and drops bubbling through it, each a
short rising tone dying away.

## hum_loop

```fun
pub fun hum_loop(f32 seconds) Vec<i16>
```

A town far off: a low, slowly wavering rumble.

## engine_loop

```fun
pub fun engine_loop(f32 hz, f32 seconds) Vec<i16>
```

An engine idling: its firing note at `hz` and the harmonics over it,
each firing a little different from the last, with the rasp of the
exhaust; played faster as it revs.

## tyre_loop

```fun
pub fun tyre_loop(f32 seconds) Vec<i16>
```

Tyres rolling on asphalt: a soft roar.

## static_loop

```fun
pub fun static_loop(f32 seconds) Vec<i16>
```

What comes over a radio with nothing being sent: hiss, and crackles
through it.

## footstep

```fun
pub fun footstep(u32 seed) Vec<i16>
```

A footstep on stone, variation `seed`: the heel strike, a thud and a
tick, then the toe's lighter scuff.

## birdsong

```fun
pub fun birdsong(u32 seed) Vec<i16>
```

A bird's call, variation `seed`: a few chirps, each swept from one note
to another, a little apart.
