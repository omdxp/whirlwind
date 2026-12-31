<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.pads_host

Picks what reads gamepads: SDL where it's there, else GLFW.

## PadsHost

```fun
pub compound PadsHost {
  SdlPads  sdl;
  GlfwPads glfw;
  flag     by_sdl;
}
```

Whichever reads them, held where it can't move.

### PadsHost.pads

```fun
pub pads() Pads
```

## pads_open

```fun
pub fun pads_open(PadsHost* host)
```
