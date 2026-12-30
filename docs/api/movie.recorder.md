<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# movie.recorder

Recording a scene or a game as it plays, for as long as each picture
takes to draw: while it's on, time goes by one picture at a time rather
than by the clock, so the movie is smooth at any size however slow it is
to draw, and the sound is mixed to match rather than played.

There is one recorder a program, `recorder()`, started before the window
opens. The backends hand it each finished frame and take their time from
it, the frame loop stops once it has what it was asked for, and it
finishes the file when the window closes.

## RECORD_RATE

```fun
pub const num RECORD_RATE = 48000;
```

Samples of sound a second.

## RecordOptions

```fun
pub compound RecordOptions {
  str  path;
  num  fps;
  f64  seconds;
  num  frames;
  str  codec;
  f64  megabits;
  flag show;
}
```

What a recording is asked to be: where it goes, pictures a second (0 for
60, or 25 in a GIF), how long it lasts in seconds or in pictures (0 for
as long as the scene does), the codec and megabits a second (see `MovieSpec`), and
whether its window is shown as it's made.

## Recorder

```fun
pub compound Recorder {
  flag                      on;
  RecordOptions             asked;
  // Pictures to stop after, 0 for never, and whether nobody asked for
  // that many.
  num                       wanted;
  flag                      by_default;
  // Pictures written, and whether this frame's has been handed over.
  num                       pictures;
  flag                      taken;
  // Frames still to draw and leave out, time standing still.
  num                       settling;
  MovieWriter               writer;
  flag                      writing;
  u8*                       rgba;
  num                       width;
  num                       height;
  // Mixes the next samples of sound on `device`, nil without any.
  fun(raw*, raw*, i32) void mix;
  raw*                      device;
  num                       heard;
  i16*                      samples;
  JobSystem*                workers;
  f64                       began;
  str                       failed;
}
```

### Recorder.start

```fun
pub start(RecordOptions asked)
```

Records from here on. The window opened next is what's recorded.

### Recorder.lasting

```fun
pub lasting(f64 seconds)
```

Has the recording last `seconds`, a scene's own length, unless it was
asked to last some other time.

### Recorder.hear

```fun
pub hear(raw* device, fun(raw*, raw*, i32) void mix)
```

The sound recorded is what `mix(device, out, count)` gives: `count`
more samples, each a left and a right one.

### Recorder.stop_hearing

```fun
pub stop_hearing()
```

Hears nothing from here on, as before what it hears is closed.

### Recorder.settle

```fun
pub settle(num frames)
```

Leaves out this frame and the next, `frames` in all, time standing
still as they're drawn: light gathered from frame to frame settles
after a cut before it's recorded.

### Recorder.step

```fun
pub step() f32
```

Seconds each picture stands for, 0 for one that's left out.

### Recorder.now

```fun
pub now() f64
```

Seconds recorded so far.

### Recorder.done

```fun
pub done() flag
```

Whether it has all it was asked for, or can't go on.

### Recorder.went_wrong

```fun
pub went_wrong() flag
```

Whether a recording was asked for and couldn't be made.

### Recorder.take

```fun
pub take(u8* px, num width, num height, flag bgra, flag upward)
```

Takes a finished frame: `width` by `height` pixels of four bytes, top
row first unless `upward`, blue first when `bgra`.

### Recorder.frame_done

```fun
pub frame_done()
```

Ends a frame: its picture is written, or the one before again if none
came, with the sound that goes with it.

### Recorder.finish

```fun
pub finish()
```

Finishes the file and says what was recorded.

## record_flags

```fun
pub fun record_flags(Vec<str>* with_values)
```

The options a program takes to be recorded, each with a value but `-show`:
`-record FILE`, `-fps N`, `-seconds S` or `-frames N`, `-codec NAME` and
`-megabits M`.

## record_as_asked

```fun
pub fun record_as_asked(CliArgs* cli) str
```

Starts recording when `cli` asks for it. What's wrong with how it's
asked, or "".

## recorder

```fun
pub fun recorder() Recorder*
```

The program's recorder, off until `start`.
