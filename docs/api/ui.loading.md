<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ui.loading

What a window shows while what it's for loads: a line drawing itself as
more is ready, the game's own if it has one, and what's being loaded
under it. The loading stops now and then to draw a frame, so the window
keeps answering.

## Loading

```fun
pub compound Loading {
  Gfx       gfx;
  Color     behind;
  Color     ink;
  // The line, a height of 1 from its foot at y 0 and with x 0 in the
  // middle, the nearer the brighter by z; a bar where it's empty.
  Vec<Vec3> line;
  // How much is ready, and how much of that is shown yet.
  f32       ready;
  f32       shown;
  f64       drawn_at;
}
```

### Loading.step

```fun
pub step(f32 ready, str what) flag
```

Says that `ready` of it all, from 0 to 1, is loaded and `what` comes
next. Returns false once the window's been closed, for the loading to
be given up.

### Loading.free

```fun
pub free()
```

## loading

```fun
pub fun loading(
  Gfx   gfx,
  Color behind = rgba(9, 9, 11, 255),
  Color ink    = rgba(255, 196, 41, 255)
) Loading
```

A loading screen in `gfx`'s window, its line in `ink` over `behind`.
