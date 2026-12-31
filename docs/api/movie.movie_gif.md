<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# movie.movie_gif

A recording as an animated GIF, which plays anywhere a picture shows.
Each picture gets the 255 colours that suit it best, dithered in a fixed
pattern so still parts stay still, and only what changed is stored.

## GifFile

```fun
pub compound GifFile {
  MovieSpec spec;
  File      file;
  num       pictures;
  // What the pictures so far leave showing, three bytes a pixel.
  u8*       shown;
  // Each pixel's palette entry in the picture being written.
  u8*       entries;
  num*      counts;
  // What the pixels in each cell come to in red, green and blue.
  num*      sums;
  u8*       nearest;
  // The code for each code followed by each entry, 0 for none yet.
  u16*      follow;
  flag      failed;
}
```

### GifFile.picture

```fun
pub picture(u8* rgba) flag
```

### GifFile.sound

```fun
pub sound(i16* samples, num count) flag
```

GIFs have no sound.

### GifFile.finish

```fun
pub finish() str
```

## gif_open

```fun
pub fun gif_open(str path, MovieSpec spec, GifFile* out) str
```
