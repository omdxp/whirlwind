<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.platform

The platform layer on GLFW: a window with an OpenGL 3.3 core context,
input, and time.

## Window

```fun
pub compound Window {
  raw*      handle;
  GL        gl;
  // Wheel movement during the last `poll`, the text typed, and the keys
  // pressed, each repeat a key makes as it's held counted again.
  f64       scroll;
  str       typed;
  Vec<i32>  pressed;
  // Whether the mouse is held, hidden and free to move without end; where
  // it was at the last `poll`, and how far it moved during it.
  flag      held;
  f64       was_x;
  f64       was_y;
  f32       moved_x;
  f32       moved_y;
  // The most frames a second, or 0.
  num       limit;
  // What reads gamepads, once one's asked for.
  PadsHost* pads;
}
```

An open window and its OpenGL context.

### Window.should_close

```fun
pub should_close() flag
```

True once the user has asked the window to close.

### Window.request_close

```fun
pub request_close()
```

### Window.focused

```fun
pub focused() flag
```

Whether it's the window in front, that keys go to.

### Window.present

```fun
pub present()
```

Shows the frame just drawn.

### Window.poll

```fun
pub poll()
```

Takes in window and input events.

### Window.hold_mouse

```fun
pub hold_mouse(flag on)
```

Holds the mouse, hidden and never running out of room, for a game that
looks round with it; or gives it back.

### Window.key_pressed

```fun
pub key_pressed(i32 key) flag
```

Whether `key` went down, or repeated as it was held, during the last
`poll`.

### Window.pixel_width

```fun
pub pixel_width() i32
```

The drawable size in pixels, which a high-density display makes larger
than the window's size in screen units.

### Window.pixel_height

```fun
pub pixel_height() i32
```

### Window.width

```fun
pub width() i32
```

The window's size in screen units, the space mouse positions use.

### Window.height

```fun
pub height() i32
```

### Window.key_down

```fun
pub key_down(i32 key) flag
```

### Window.mouse_down

```fun
pub mouse_down(i32 button) flag
```

### Window.mouse_x

```fun
pub mouse_x() f32
```

### Window.mouse_y

```fun
pub mouse_y() f32
```

### Window.gamepads

```fun
pub gamepads() Pads
```

The gamepads plugged in, looked for from the first time they're asked
for.

### Window.close

```fun
pub close()
```

Closes the window and shuts GLFW down.

## window_open

```fun
pub fun window_open(
  i32  width,
  i32  height,
  str  title,
  flag vsync,
  flag visible = true,
  flag bare    = false
) Result<Window, str>
```

Opens a `width` by `height` window titled `title` with an OpenGL 3.3 core
context current on this thread. `vsync` waits for the display between
frames; one not `visible` is drawn into without being shown, and one
`bare` keeps the size it's given, however large the screen. It fails with
"no window" where there can't be one, as with no display.

## window_open_vulkan

```fun
pub fun window_open_vulkan(
  i32  width,
  i32  height,
  str  title,
  raw* get_instance_proc_addr,
  flag visible,
  flag bare = false
) Result<Window, str>
```

Opens a `width` by `height` window titled `title` with no OpenGL context,
for Vulkan to draw into. `get_instance_proc_addr` is the Vulkan loader's
entry point, which GLFW uses to make the window's surface. One not
`visible` or `bare` is as `window_open` has it.

## elapsed

```fun
pub fun elapsed() f64
```

Seconds since GLFW started.
