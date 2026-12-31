<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.gfx_dry

A `Gfx` with no window behind it, for tests: it draws nothing, and what's
held down and where the mouse is are whatever the test says.

## DryPads

```fun
pub compound DryPads {
  flag           there;
  PadKind        make;
  Vec<PadButton> held;
}
```

One gamepad, holding down whatever it's told.

### DryPads.refresh

```fun
pub refresh()
```

### DryPads.present

```fun
pub present(num pad) flag
```

### DryPads.kind

```fun
pub kind(num _pad) PadKind
```

### DryPads.name

```fun
pub name(num _pad) str
```

### DryPads.down

```fun
pub down(num pad, PadButton button) flag
```

### DryPads.axis

```fun
pub axis(num _pad, PadAxis _axis) f32
```

### DryPads.rumble

```fun
pub rumble(num _pad, f32 _low, f32 _high, f32 _seconds)
```

### DryPads.rumble_triggers

```fun
pub rumble_triggers(num _pad, f32 _left, f32 _right, f32 _seconds)
```

### DryPads.resist

```fun
pub resist(num _pad, f32 _left, f32 _right)
```

### DryPads.glow

```fun
pub glow(num _pad, Color _color)
```

### DryPads.close

```fun
pub close()
```

## DryGfx

```fun
pub compound DryGfx {
  f32      wide;
  f32      tall;
  // What's held on the keyboard, the mouse and the gamepad.
  Vec<Key> keys;
  DryPads  gamepads;
  flag     clicks;
  f32      x;
  f32      y;
  f32      wheels;
  flag     holds_mouse;
  flag     ends;
  // How many things have been drawn.
  num      drawn;
  f32      frame;
}
```

### DryGfx.hold

```fun
pub hold(Key key)
```

Holds just `key` down on the keyboard.

### DryGfx.hold_button

```fun
pub hold_button(PadButton button)
```

Plugs a gamepad in and holds just `button` down on it.

### DryGfx.let_go

```fun
pub let_go()
```

Lets go of everything.

### DryGfx.free

```fun
pub free()
```

### DryGfx.begin_frame

```fun
pub begin_frame(Color _clear)
```

### DryGfx.end_frame

```fun
pub end_frame()
```

### DryGfx.should_close

```fun
pub should_close() flag
```

### DryGfx.quit

```fun
pub quit()
```

### DryGfx.show_as

```fun
pub show_as(Showing d)
```

### DryGfx.focused

```fun
pub focused() flag
```

### DryGfx.width

```fun
pub width() f32
```

### DryGfx.height

```fun
pub height() f32
```

### DryGfx.camera

```fun
pub camera(Cam2D _cam)
```

### DryGfx.screen

```fun
pub screen()
```

### DryGfx.sprite

```fun
pub sprite(
  Tex2D     _tex,
  Rectangle _src,
  f32       _x,
  f32       _y,
  f32       _w,
  f32       _h,
  f32       _degrees,
  Color     _tint
)
```

### DryGfx.rect

```fun
pub rect(Rectangle _r, Color _color)
```

### DryGfx.fade

```fun
pub fade(Rectangle _r, Color _from, Color _to)
```

### DryGfx.relief

```fun
pub relief(Relief* _land, ReliefView* _view)
```

### DryGfx.text

```fun
pub text(str _s, f32 _x, f32 _y, f32 _size, Color _color)
```

### DryGfx.text_width

```fun
pub text_width(str s, f32 size) f32
```

### DryGfx.use_font

```fun
pub use_font(str _path) str
```

### DryGfx.upload

```fun
pub upload(u8* _rgba, i32 w, i32 h) Tex2D
```

### DryGfx.unload

```fun
pub unload(Tex2D _tex)
```

### DryGfx.key_down

```fun
pub key_down(Key key) flag
```

### DryGfx.key_pressed

```fun
pub key_pressed(Key _key) flag
```

### DryGfx.typed

```fun
pub typed() str
```

### DryGfx.mouse_down

```fun
pub mouse_down(MouseButton button) flag
```

### DryGfx.mouse_x

```fun
pub mouse_x() f32
```

### DryGfx.mouse_y

```fun
pub mouse_y() f32
```

### DryGfx.hold_mouse

```fun
pub hold_mouse(flag on)
```

### DryGfx.mouse_held

```fun
pub mouse_held() flag
```

### DryGfx.mouse_moved_x

```fun
pub mouse_moved_x() f32
```

### DryGfx.mouse_moved_y

```fun
pub mouse_moved_y() f32
```

### DryGfx.wheel

```fun
pub wheel() f32
```

### DryGfx.pads

```fun
pub pads() Pads
```

### DryGfx.time

```fun
pub time() f64
```

### DryGfx.frame_time

```fun
pub frame_time() f32
```

### DryGfx.fps

```fun
pub fps() num
```

### DryGfx.gpu_time

```fun
pub gpu_time() f32
```

### DryGfx.gpu_memory

```fun
pub gpu_memory() MemoryUse
```

### DryGfx.gpu

```fun
pub gpu() Gpu
```

### DryGfx.screenshot

```fun
pub screenshot(str _path)
```

### DryGfx.name

```fun
pub name() str
```

## dry_gfx

```fun
pub fun dry_gfx(f32 wide, f32 tall) DryGfx
```
