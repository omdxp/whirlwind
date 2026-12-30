<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# movie.movie_frames

A recording as numbered PNG files with its sound in a WAV beside them,
for editors and encoders that take frames, losing nothing.

## FrameFiles

```fun
pub compound FrameFiles {
  MovieSpec  spec;
  // Files are named `stem`, a number and `.png`.
  str        stem;
  str        sound_path;
  num        pictures;
  Vec<i16>   samples;
  JobSystem* workers;
  JobCounter writing;
  // Set by a worker whose file couldn't be written.
  flag       failed;
}
```

### FrameFiles.picture

```fun
pub picture(u8* rgba) flag
```

### FrameFiles.sound

```fun
pub sound(i16* samples, num count) flag
```

### FrameFiles.finish

```fun
pub finish() str
```

## frame_files_open

```fun
pub fun frame_files_open(str path, MovieSpec spec, FrameFiles* out) str
```

Writes frames to `path`: a directory, or a file name whose number goes
before `.png`.
