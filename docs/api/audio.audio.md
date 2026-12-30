<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# audio.audio

Sound effects on OpenAL, loaded while the program runs rather than
linked, so a machine without OpenAL still runs every scene, silently.
Sounds can be built in code from a tone, which needs no asset files.

OpenAL comes with macOS. On Linux it's the libopenal1 package, and on
Windows OpenAL Soft, which scripts/fetch-openal.sh puts in vendor/openal
and packaged games keep beside them.

## Waveform

```fun
pub enum Waveform {
  Sine,
  Square,
  Noise,
}
```

The shape of a generated tone.

## TONE_RATE

```fun
pub const num TONE_RATE = 44100;
```

Samples per second for generated sounds.

## Sound

```fun
pub compound Sound {
  u32 buffer;
}
```

A loaded sound, ready to play. A buffer of 0 plays as silence.

## Audio

```fun
pub compound Audio {
  Library                      lib;
  raw*                         device;
  raw*                         context;
  // Sources sounds play through, reused once they finish; and which of
  // the looping ones are held.
  u32[VOICES]                  voices;
  flag[VOICES]                 held;
  // The voices heard clear however muffled the rest are.
  flag[VOICES]                 clear;
  // The voices that are music, how loud each voice was asked to be, and
  // the share of that music and the rest are given.
  flag[VOICES]                 musical;
  f32[VOICES]                  asked;
  f32                          of_music;
  f32                          of_world;
  // The filter that muffles, 0 where OpenAL has none, and how muffled
  // everything is now, from 0 to 1.
  u32                          filter;
  // The filter a voice muffled alone is given, set again for each.
  u32                          own_filter;
  f32                          muffled;
  // False when no OpenAL or no audio device was found.
  flag                         ready;
  fun(str) raw*                alcOpenDevice;
  fun(raw*, raw*) raw*         alcCreateContext;
  fun(raw*) u8                 alcMakeContextCurrent;
  fun(raw*) void               alcDestroyContext;
  fun(raw*) u8                 alcCloseDevice;
  fun(i32, u32*) void          alGenBuffers;
  fun(i32, u32*) void          alDeleteBuffers;
  fun(u32, i32, raw*, i32, i32) void alBufferData;
  fun(i32, u32*) void          alGenSources;
  fun(i32, u32*) void          alDeleteSources;
  fun(u32, i32, i32) void      alSourcei;
  fun(u32, i32, f32) void      alSourcef;
  fun(u32, i32, i32*) void     alGetSourcei;
  fun(u32) void                alSourcePlay;
  fun(u32) void                alSourceStop;
  fun(u32, i32, f32, f32, f32) void alSource3f;
  fun(i32, f32, f32, f32) void alListener3f;
  fun(i32, f32*) void          alListenerfv;
  fun(i32) void                alDistanceModel;
  fun(f32) void                alDopplerFactor;
  fun(i32, u32*) void          alGenFilters;
  fun(i32, u32*) void          alDeleteFilters;
  fun(u32, i32, i32) void      alFilteri;
  fun(u32, i32, f32) void      alFilterf;
}
```

The audio device and the OpenAL functions Whirlwind calls.

### Audio.load_samples

```fun
pub load_samples(i16* samples, num count, num rate) Sound
```

A sound from `count` mono 16-bit samples at `rate` per second.

### Audio.load_stereo

```fun
pub load_stereo(i16* samples, num count, num rate) Sound
```

A sound from `count` pairs of 16-bit samples, left then right, at
`rate` pairs a second. It has a width of its own, so it's heard the
same wherever the listener is, as music is.

### Audio.tone

```fun
pub tone(Waveform form, f32 hz, f32 seconds) Sound
```

A sound `seconds` long of `form` at `hz`, fading out to silence.

### Audio.play

```fun
pub play(Sound s, f32 volume)
```

Plays `s` at `volume`, from 0 to 1, on a voice that isn't busy, as
heard wherever the listener is. With every voice busy, the sound is
skipped.

### Audio.play_at

```fun
pub play_at(Sound s, f32 volume, f32 pitch, f32 x, f32 y, f32 z, f32 near)
```

Plays `s` once from the point (`x`, `y`, `z`), at `volume` where it's
`near` metres off, quieter further, and at `pitch` times its speed.

### Audio.hold

```fun
pub hold(Sound s, f32 volume, f32 x, f32 y, f32 z, f32 near) num
```

Starts `s` looping from the point (`x`, `y`, `z`), heard at `volume`
`near` metres off; returns the voice it holds, for `move` and
`release`, or -1 when none is free. A loop `near` 0 is heard the same
wherever the listener is, as wind is.

### Audio.move

```fun
pub move(num v, f32 x, f32 y, f32 z, f32 vx, f32 vy, f32 vz, f32 volume, f32 pitch)
```

Moves held voice `v` to (`x`, `y`, `z`), moving at (`vx`, `vy`,
`vz`) metres a second, and sets its volume and pitch.

### Audio.falloff

```fun
pub falloff(num v, f32 rolloff)
```

How steeply held voice `v` fades with distance: 1 as sound in the
open does, more for one that should only be heard close, as water
past its banks.

### Audio.seek

```fun
pub seek(num v, f32 seconds)
```

Takes held voice `v` to `seconds` into its sound, so two of one sound
needn't be heard in step.

### Audio.muffle

```fun
pub muffle(f32 amount)
```

Hears everything as from inside water, by `amount` from 0, in the
open, to 1, well under: quieter and its highs lost. The voices given
to `keep_clear` stay as they were. Without filters in the machine's
OpenAL nothing changes.

### Audio.muffle_voice

```fun
pub muffle_voice(num v, f32 amount)
```

Hears held voice `v` alone as from inside water by `amount`, as
`muffle` does everything; it's then out of what that does.

### Audio.keep_clear

```fun
pub keep_clear(num v)
```

Keeps held voice `v` out of what `muffle` does, for what's heard
inside the water or isn't in the world at all.

### Audio.release

```fun
pub release(num v)
```

Stops held voice `v` and frees it.

### Audio.listen

```fun
pub listen(f32 x, f32 y, f32 z, f32 vx, f32 vy, f32 vz, f32 fx, f32 fy, f32 fz)
```

Hears from (`x`, `y`, `z`), moving at (`vx`, `vy`, `vz`), facing
(`fx`, `fy`, `fz`) with y up.

### Audio.is_music

```fun
pub is_music(num v)
```

Has held voice `v` be music to `mix`, rather than part of the world.

### Audio.mix

```fun
pub mix(f32 world, f32 music)
```

How loud the world and the music are heard beside each other, each
from 0, not at all, to 1, as a player has them.

### Audio.loudness

```fun
pub loudness(f32 gain)
```

How loud everything is heard, 1 as it was recorded.

### Audio.unload

```fun
pub unload(Sound* s)
```

### Audio.close

```fun
pub close()
```

Stops every sound and closes the device.

## openal_library

```fun
pub fun openal_library() str
```

Where OpenAL Soft is on Windows, from the engine's own directory.

## audio_open

```fun
pub fun audio_open(Audio* a)
```

Opens the default audio device, or while recording one that's only heard
in the recording. Without OpenAL or a device, `ready` is
false and every sound plays as silence.

## tone_sample

```fun
pub fun tone_sample(Waveform form, f32 hz, num i, num frames, u32* noise) i32
```

The 16-bit sample at frame `i` of a tone at `hz`, fading out over
`frames` frames.
