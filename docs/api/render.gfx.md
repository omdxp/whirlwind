<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.gfx

What game code draws and reads input through, whichever backend runs
underneath: `GlGfx` on OpenGL or `VkGfx` on Vulkan, picked by name with
`gfx_open`. A scene written against `Gfx` runs unchanged on either.

## Tex2D

```fun
pub compound Tex2D {
  u32 id;
  i32 width;
  i32 height;
}
```

A texture as a backend holds it: `id` names it to the backend that
uploaded it, an OpenGL texture name or a slot in Vulkan's texture table.

## PadButton

```fun
pub enum PadButton {
  A           = 0,
  B           = 1,
  X           = 2,
  Y           = 3,
  LeftBumper  = 4,
  RightBumper = 5,
  Back        = 6,
  Start       = 7,
  Guide       = 8,
  LeftThumb   = 9,
  RightThumb  = 10,
  DpadUp      = 11,
  DpadRight   = 12,
  DpadDown    = 13,
  DpadLeft    = 14,
}
```

Gamepad buttons, numbered as GLFW numbers them.

## PadAxis

```fun
pub enum PadAxis {
  LeftX  = 0,
  LeftY  = 1,
  RightX = 2,
  RightY = 3,
}
```

Gamepad axes, from -1 to 1.

## Gfx

```fun
pub shape Gfx {
  // Takes in input and starts a frame cleared to `clear`, drawing in
  // screen space.
  begin_frame(Color clear);
  // Shows the frame.
  end_frame();
  // True once the user has asked to quit.
  should_close() flag;
  // The window's size in screen units, the space drawing and the mouse use.
  width() f32;
  height() f32;

  // Draws in world space through `cam` until `screen` is called.
  camera(Cam2D cam);
  // Draws in screen space, origin top-left, y down.
  screen();
  // The `src` region of `tex`, as a `w` by `h` quad centered on `x, y` and
  // turned by `degrees`.
  sprite(Tex2D tex, Rectangle src, f32 x, f32 y, f32 w, f32 h, f32 degrees, Color tint);
  // A filled rectangle.
  rect(Rectangle r, Color color);
  // `s` with its top-left corner at `x, y`, `size` pixels tall.
  text(str s, f32 x, f32 y, f32 size, Color color);
  // How wide `text` draws `s` at `size`.
  text_width(str s, f32 size) f32;
  // Draws text in the TrueType font at `path` from now on. Why it
  // couldn't, or "", keeping the font it had.
  use_font(str path) str;

  // Uploads `w` by `h` RGBA pixels, top row first.
  upload(u8* rgba, i32 w, i32 h) Tex2D;
  unload(Tex2D tex);

  key_down(Key key) flag;
  // Whether `key` went down this frame, or repeated as it was held.
  key_pressed(Key key) flag;
  // The text typed this frame, as UTF-8.
  typed() str;
  mouse_down(MouseButton button) flag;
  // Where the mouse is, in screen units from the window's top left.
  mouse_x() f32;
  mouse_y() f32;
  // Holds the mouse, hidden and free to move without end, or gives it back.
  hold_mouse(flag on);
  mouse_held() flag;
  // How far it moved this frame while held, in screen units, right and
  // down.
  mouse_moved_x() f32;
  mouse_moved_y() f32;
  // Wheel movement this frame; positive is away from the user.
  wheel() f32;
  pad_down(i32 pad, PadButton button) flag;
  pad_axis(i32 pad, PadAxis axis) f32;

  // Seconds since the backend started.
  time() f64;
  // Seconds the last frame took.
  frame_time() f32;
  // Frames a second, averaged over the last second or so.
  fps() num;
  // Saves the frame being drawn as a PNG once `end_frame` finishes it.
  screenshot(str path);
  // Which backend this is, for messages.
  name() str;
}
```
