<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# movie.movie

What a recording is written through: pictures and sound go to a
`MovieWriter`, one for each kind of file. `movie_open` in `movie_host`
picks it by the file's name.

## MovieSpec

```fun
pub compound MovieSpec {
  num  width;
  num  height;
  num  fps;
  str  codec;
  f64  megabits;
  flag sound;
  num  rate;
}
```

How a movie is made: its size in pixels, pictures a second, the codec
asked for ("h264", "h265" or "av1", or "" for whichever suits the size),
how many megabits a second it may take (0 picks one), whether it has
sound, and how many samples of that play a second.

## MovieWriter

```fun
pub shape MovieWriter {
  // Adds a picture: `width` by `height` RGBA pixels, top row first.
  picture(u8* rgba) flag;
  // Adds `count` samples of sound, each a left and a right one.
  sound(i16* samples, num count) flag;
  // Finishes the file and frees the writer. Why it's no good, or "".
  finish() str;
}
```

## movie_codec

```fun
pub fun movie_codec(MovieSpec* spec) str
```

The codec a movie of `spec` is written in: the one asked for, or H.264,
which plays everywhere, up to the largest picture it's encoded at, and
H.265 past that.

## movie_bits

```fun
pub fun movie_bits(MovieSpec* spec, str codec) num
```

Bits a second for a movie of `spec`: what was asked for, or enough that
foliage and grain hold up, less for the codecs that need less.
