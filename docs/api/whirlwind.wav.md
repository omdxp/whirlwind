<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.wav

Sound read from WAV files: 8, 16 or 24-bit PCM or 32-bit float, at any
rate, mixed down to one channel, as sounds placed in the world play.

## Wav

```fun
pub compound Wav {
  Vec<i16> samples;
  num rate;
}
```

A WAV file's samples, mixed to one channel, and how many play a second.

### Wav.free

```fun
pub free()
```

## wav_read

```fun
pub fun wav_read(str path) Result<Wav, Error>
```

Reads the WAV file at `path`.

## wav_parse

```fun
pub fun wav_parse(u8* data, num len) Result<Wav, Error>
```

Reads a WAV file from `len` bytes at `data`.

## wav_write

```fun
pub fun wav_write(str path, i16* samples, num count, num channels, num rate) flag
```

Writes `count` samples of 16-bit sound at `rate` a second, each one value
for each of `channels`, to `path` as a WAV. Returns false when the file
can't be written.
