<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.audio

Sound effects on OpenAL, loaded while the program runs rather than
linked, so a machine without OpenAL still runs every scene, silently.
Sounds can be built in code from a tone, which needs no asset files.

OpenAL comes with macOS. On Linux it's the libopenal1 package, and on
Windows OpenAL Soft's OpenAL32.dll or soft_oal.dll next to the program or
on PATH.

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
  Library lib;
  raw* device;
  raw* context;
  // Sources sounds play through, reused once they finish.
  u32[16] voices;
  // False when no OpenAL or no audio device was found.
  flag ready;
  fun(str) raw* alcOpenDevice;
  fun(raw*, raw*) raw* alcCreateContext;
  fun(raw*) u8 alcMakeContextCurrent;
  fun(raw*) void alcDestroyContext;
  fun(raw*) u8 alcCloseDevice;
  fun(i32, u32*) void alGenBuffers;
  fun(i32, u32*) void alDeleteBuffers;
  fun(u32, i32, raw*, i32, i32) void alBufferData;
  fun(i32, u32*) void alGenSources;
  fun(i32, u32*) void alDeleteSources;
  fun(u32, i32, i32) void alSourcei;
  fun(u32, i32, f32) void alSourcef;
  fun(u32, i32, i32*) void alGetSourcei;
  fun(u32) void alSourcePlay;
  fun(u32) void alSourceStop;
}
```

The audio device and the OpenAL functions Whirlwind calls.

### Audio.load_samples

```fun
pub load_samples(i16* samples, num count, num rate) Sound
```

A sound from `count` mono 16-bit samples at `rate` per second.

### Audio.tone

```fun
pub tone(Waveform form, f32 hz, f32 seconds) Sound
```

A sound `seconds` long of `form` at `hz`, fading out to silence.

### Audio.play

```fun
pub play(Sound s, f32 volume)
```

Plays `s` at `volume`, from 0 to 1, on a voice that isn't busy. With
every voice busy, the sound is skipped.

### Audio.unload

```fun
pub unload(Sound* s)
```

### Audio.close

```fun
pub close()
```

Stops every sound and closes the device.

## audio_open

```fun
pub fun audio_open(Audio* a)
```

Opens the default audio device. Without OpenAL or a device, `ready` is
false and every sound plays as silence.

## tone_sample

```fun
pub fun tone_sample(Waveform form, f32 hz, num i, num frames, u32* noise) i32
```

The 16-bit sample at frame `i` of a tone at `hz`, fading out over
`frames` frames.
