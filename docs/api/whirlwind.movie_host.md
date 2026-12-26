<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.movie_host

The writer a recording goes through, by its file's name: numbered PNG
files or an animated GIF by Whirlwind itself, an MP4 by the encoders that
come with Windows, and any other movie, or an MP4 elsewhere, by ffmpeg.

## MovieOpened

```fun
pub enum MovieOpened {
  Writer(MovieWriter),
  // Why it couldn't be made.
  Failed(str),
}
```

## is_gif

```fun
pub fun is_gif(str path) flag
```

Whether a recording to `path` is a GIF, which is kept to fewer pictures
a second than video.

## movie_open

```fun
pub fun movie_open(str path, MovieSpec spec) MovieOpened
```

Starts a movie at `path`.
