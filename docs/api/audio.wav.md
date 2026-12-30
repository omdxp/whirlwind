<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# audio.wav

Sound read from WAV files: 8, 16 or 24-bit PCM or 32-bit float, at any
rate, mixed down to one channel, as sounds placed in the world play, or
kept in two, as music does.

## Wav

```fun
pub compound Wav {
  Vec<i16> samples;
  num      channels;
  num      rate;
}
```

A WAV file's samples, each frame's one after another, how many a frame
has, and how many frames play a second.

### Wav.free

```fun
pub free()
```

## wav_read

```fun
pub fun wav_read(str path, flag kept = false) Result<Wav, Error>
```

Reads the WAV file at `path`, mixed to one channel, or `kept` as its
left and right.

## wav_parse

```fun
pub fun wav_parse(u8* data, num len, flag kept = false) Result<Wav, Error>
```

Reads a WAV file from `len` bytes at `data`, mixed to one channel, or
`kept` as its left and right, both the same where it has only one.

## wav_write

```fun
pub fun wav_write(str path, i16* samples, num count, num channels, num rate) flag
```

Writes `count` samples of 16-bit sound at `rate` a second, each one value
for each of `channels`, to `path` as a WAV. Returns false when the file
can't be written.
