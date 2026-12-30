<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# movie.movie_ffmpeg

A recording through ffmpeg, where it's installed: every codec and kind of
file it knows. Pictures go to it down a pipe as they're drawn; the sound
is kept in a file beside and joined on once the pictures end.

## FfmpegFile

```fun
pub compound FfmpegFile {
  MovieSpec                     spec;
  str                           path;
  // The pictures alone, until the sound is joined on.
  str                           silent;
  Vec<i16>                      samples;
  Library                       c;
  raw*                          pipe;
  fun(raw*, u64, u64, raw*) u64 write;
  fun(raw*) i32                 close;
}
```

### FfmpegFile.picture

```fun
pub picture(u8* rgba) flag
```

### FfmpegFile.sound

```fun
pub sound(i16* samples, num count) flag
```

### FfmpegFile.finish

```fun
pub finish() str
```

## ffmpeg_open

```fun
pub fun ffmpeg_open(str path, MovieSpec spec, FfmpegFile* out) str
```

Starts ffmpeg writing to `path`. Why it can't, or "".
