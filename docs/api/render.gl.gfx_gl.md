<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.gl.gfx_gl

Whirlwind's own backend for `Gfx`: a GLFW window and the OpenGL sprite
batcher.

## GlGfx

```fun
pub compound GlGfx {
  Window      window;
  SpriteBatch batch;
  f64         started;
  f64         frame_start;
  f32         last_frame;
  // Frames counted toward the current one-second `fps` window.
  num         window_frames;
  f64         window_start;
  num         shown_fps;
  // Wheel movement for the frame in progress.
  f32         frame_wheel;
  str         pending_shot;
}
```

### GlGfx.begin_frame

```fun
pub begin_frame(Color clear)
```

### GlGfx.end_frame

```fun
pub end_frame()
```

### GlGfx.should_close

```fun
pub should_close() flag
```

### GlGfx.show_as

```fun
pub show_as(Showing d)
```

### GlGfx.focused

```fun
pub focused() flag
```

### GlGfx.quit

```fun
pub quit()
```

### GlGfx.width

```fun
pub width() f32
```

### GlGfx.height

```fun
pub height() f32
```

### GlGfx.camera

```fun
pub camera(Cam2D cam)
```

### GlGfx.screen

```fun
pub screen()
```

### GlGfx.sprite

```fun
pub sprite(
  Tex2D     tex,
  Rectangle src,
  f32       x,
  f32       y,
  f32       w,
  f32       h,
  f32       degrees,
  Color     tint
)
```

### GlGfx.relief

```fun
pub relief(Relief* land, ReliefView* view)
```

### GlGfx.fade

```fun
pub fade(Rectangle r, Color from, Color to)
```

### GlGfx.rect

```fun
pub rect(Rectangle r, Color color)
```

### GlGfx.text

```fun
pub text(str s, f32 x, f32 y, f32 size, Color color)
```

### GlGfx.text_width

```fun
pub text_width(str s, f32 size) f32
```

### GlGfx.use_font

```fun
pub use_font(str path) str
```

### GlGfx.upload

```fun
pub upload(u8* rgba, i32 w, i32 h) Tex2D
```

### GlGfx.unload

```fun
pub unload(Tex2D tex)
```

### GlGfx.key_down

```fun
pub key_down(Key key) flag
```

### GlGfx.key_pressed

```fun
pub key_pressed(Key key) flag
```

### GlGfx.typed

```fun
pub typed() str
```

### GlGfx.mouse_down

```fun
pub mouse_down(MouseButton button) flag
```

### GlGfx.mouse_x

```fun
pub mouse_x() f32
```

### GlGfx.mouse_y

```fun
pub mouse_y() f32
```

### GlGfx.hold_mouse

```fun
pub hold_mouse(flag on)
```

### GlGfx.mouse_held

```fun
pub mouse_held() flag
```

### GlGfx.mouse_moved_x

```fun
pub mouse_moved_x() f32
```

### GlGfx.mouse_moved_y

```fun
pub mouse_moved_y() f32
```

### GlGfx.wheel

```fun
pub wheel() f32
```

### GlGfx.pads

```fun
pub pads() Pads
```

### GlGfx.time

```fun
pub time() f64
```

A recording's time goes by its pictures, however long each takes.

### GlGfx.frame_time

```fun
pub frame_time() f32
```

### GlGfx.fps

```fun
pub fps() num
```

### GlGfx.gpu_time

```fun
pub gpu_time() f32
```

### GlGfx.gpu_memory

```fun
pub gpu_memory() MemoryUse
```

### GlGfx.gpu

```fun
pub gpu() Gpu
```

### GlGfx.screenshot

```fun
pub screenshot(str path)
```

### GlGfx.name

```fun
pub name() str
```

## gl_gfx_open

```fun
pub fun gl_gfx_open(i32 width, i32 height, str title, flag vsync, GlGfx* out) str
```

Opens a window and sets up the batcher. `vsync` waits for the display
between frames. Returns an error message when anything fails, or "".

## gl_gfx_close

```fun
pub fun gl_gfx_close(GlGfx* g)
```
