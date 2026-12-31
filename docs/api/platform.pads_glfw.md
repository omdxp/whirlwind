<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.pads_glfw

Gamepads read through GLFW, where SDL isn't there: every button and
stick, but nothing it can do back.

## GlfwPads

```fun
pub compound GlfwPads {
  // The slot each gamepad is in; others hold keyboards and the like.
  i32[MOST_PADS]          slots;
  GamepadState[MOST_PADS] states;
  num                     count;
}
```

### GlfwPads.refresh

```fun
pub refresh()
```

### GlfwPads.present

```fun
pub present(num pad) flag
```

### GlfwPads.name

```fun
pub name(num pad) str
```

### GlfwPads.kind

```fun
pub kind(num pad) PadKind
```

By its name, which is all GLFW says.

### GlfwPads.down

```fun
pub down(num pad, PadButton button) flag
```

### GlfwPads.axis

```fun
pub axis(num pad, PadAxis axis) f32
```

### GlfwPads.rumble

```fun
pub rumble(num pad, f32 low, f32 high, f32 seconds)
```

### GlfwPads.rumble_triggers

```fun
pub rumble_triggers(num pad, f32 left, f32 right, f32 seconds)
```

### GlfwPads.resist

```fun
pub resist(num pad, f32 left, f32 right)
```

### GlfwPads.glow

```fun
pub glow(num pad, Color color)
```

### GlfwPads.close

```fun
pub close()
```

## glfw_pads

```fun
pub fun glfw_pads(GlfwPads* out) Pads
```
