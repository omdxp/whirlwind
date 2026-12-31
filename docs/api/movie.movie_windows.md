<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# movie.movie_windows

A recording as an MP4 through Media Foundation, the encoders that come
with Windows and its graphics drivers, so nothing needs installing. Its
libraries are loaded while the program runs, and its objects are called
through the tables of functions COM gives them.

## WindowsMovie

```fun
pub compound WindowsMovie {
  MovieSpec           spec;
  // The picture as encoded: both sides even, as video's half-size colour
  // needs.
  num                 width;
  num                 height;
  Library             platform;
  Library             files;
  fun() i32           shutdown;
  fun(raw**) i32      new_type;
  fun(raw**) i32      new_sample;
  fun(u32, raw**) i32 new_buffer;
  raw*                writer;
  u32                 pictures;
  u32                 sounds;
  // How many pictures and samples of sound have gone in.
  num                 shown;
  num                 heard;
  JobSystem*          workers;
  // The first call that failed, 0 while none has.
  i32                 failed;
}
```

### WindowsMovie.picture

```fun
pub picture(u8* rgba) flag
```

### WindowsMovie.sound

```fun
pub sound(i16* samples, num count) flag
```

### WindowsMovie.finish

```fun
pub finish() str
```

## windows_movie_open

```fun
pub fun windows_movie_open(str path, MovieSpec spec, WindowsMovie* out) str
```

Starts an MP4 at `path`. Why it can't, or "".
