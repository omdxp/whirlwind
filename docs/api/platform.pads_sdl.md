<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.pads_sdl

Gamepads through SDL, loaded while the program runs and used for nothing
else: it knows every maker's, wired or not, and works what's in them.
scripts/fetch-sdl.sh puts the library in vendor/sdl.

## SdlPads

```fun
pub compound SdlPads {
  Sdl             sdl;
  raw*[MOST_PADS] open;
  num             count;
  num             refreshes;
}
```

### SdlPads.refresh

```fun
pub refresh()
```

### SdlPads.present

```fun
pub present(num pad) flag
```

### SdlPads.kind

```fun
pub kind(num pad) PadKind
```

### SdlPads.name

```fun
pub name(num pad) str
```

### SdlPads.down

```fun
pub down(num pad, PadButton button) flag
```

### SdlPads.axis

```fun
pub axis(num pad, PadAxis axis) f32
```

### SdlPads.rumble

```fun
pub rumble(num pad, f32 low, f32 high, f32 seconds)
```

### SdlPads.rumble_triggers

```fun
pub rumble_triggers(num pad, f32 left, f32 right, f32 seconds)
```

### SdlPads.resist

```fun
pub resist(num pad, f32 left, f32 right)
```

### SdlPads.glow

```fun
pub glow(num pad, Color color)
```

### SdlPads.close

```fun
pub close()
```

Lets every gamepad go as it was found: still, and its triggers loose.

## sdl_library

```fun
pub fun sdl_library() str
```

Where SDL is, from the engine's own directory.

## sdl_pads_open

```fun
pub fun sdl_pads_open(SdlPads* out) str
```

Opens SDL for gamepads into `out`; why it couldn't, or "".
