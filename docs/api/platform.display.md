<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.display

The screens a window can be on, and how it's put on one.

## WindowMode

```fun
pub enum WindowMode {
  Windowed   = 0,
  // The whole screen as it is, other windows a key away.
  Borderless = 1,
  // The whole screen to itself, set to the size asked for.
  Fullscreen = 2,
}
```

## ScreenSize

```fun
pub compound ScreenSize {
  i32 width;
  i32 height;
}
```

## Screen

```fun
pub compound Screen {
  str             name;
  // What it's set to, and how many pictures a second it shows.
  ScreenSize      now;
  i32             rate;
  // Every size it can be set to, largest first.
  Vec<ScreenSize> sizes;
}
```

## Showing

```fun
pub compound Showing {
  WindowMode mode;
  // Which screen, counted from the main one.
  num        screen;
  // The window's size, or in `Fullscreen` the screen's.
  ScreenSize size;
  // Waits for the screen between frames, so none is seen torn.
  flag       vsync;
  // The most frames a second, or 0 for as many as there are.
  num        limit;
}
```

How a game is shown.

## screens

```fun
pub fun screens() Vec<Screen>
```

Every screen there is, none before a window's opened; `free_screens`
frees them.

## free_screens

```fun
pub fun free_screens(Vec<Screen>* all)
```

## same_size

```fun
pub fun same_size(ScreenSize a, ScreenSize b) flag
```

## show_on

```fun
pub fun show_on(raw* window, Showing d)
```

Puts `window` on the screen as `d` says.

## wait_for_frame

```fun
pub fun wait_for_frame(f64 began, num limit)
```

Waits until a frame is due, the one before having begun at `began`
seconds, at no more than `limit` a second.
