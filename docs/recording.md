# Recording

Every `ww` scene and every game records itself, picture and sound:

```sh
ww valley -record valley.mp4 -size 4k
ww run -record trailer.mp4 -size 1440p -seconds 20
ww demo -record demo.gif -size 480p -seconds 5
```

While it records, time goes by one picture at a time rather than by the
clock. A picture may take a tenth of a second to draw and the movie is
still smooth, at any size, and the sound is mixed to match instead of
being played.

## Files

The file's name picks what is written.

| Name | What is written | Needs |
| --- | --- | --- |
| `.mp4` | H.264, H.265 or AV1 with AAC sound | nothing on Windows, ffmpeg elsewhere |
| `.gif` | an animated GIF that repeats, without sound | nothing |
| `.png`, or a folder | a numbered PNG for each picture, and a WAV | nothing |
| `.webm`, `.mkv`, `.mov` | what ffmpeg writes in them | ffmpeg |

## Options

- `-size` is `8k`, `4k`, `1440p`, `1080p`, `720p`, `480p` or
  `WIDTHxHEIGHT`, upright ones such as `1080x1920` too.
- `-fps` is how many pictures a second, from 1 to 240: 60 unless asked,
  or 25 in a GIF.
- `-seconds` or `-frames` is how long it lasts: the scene's own length
  unless asked, or 10 seconds where it has none.
- `-codec` is `h264`, `h265` or `av1`. H.264 plays everywhere and is used
  up to 4096 pixels across, H.265 past that.
- `-megabits` is how many megabits a second the movie may take, picked by
  its size unless asked.
- `-show` opens the window, to play while it records, until it's closed.
  Otherwise nothing is shown and the progress is printed.
- `-no-hud` leaves out the panel in the corner.

A game joined over a network goes by its server's clock, so record it
played alone or hosted.

## From code

`recorder()` in the `recorder` module is the program's one recorder.
Started before the window opens, it takes each frame from the backend and
finishes the file when the window closes. A scene with a length of its own
says so with `recorder().lasting(seconds)`. Another kind of file is another
adapter behind the `MovieWriter` port, picked in `movie_host`.
