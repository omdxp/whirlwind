<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.input

Input actions: game code asks about "jump" or "move_x", and bindings map
those names to keys, mouse buttons and gamepad controls. Each frame takes
one snapshot of the hardware, so `pressed` and `released` see the same
state everywhere in that frame.

## Source

```fun
pub enum Source {
  Key(Key),
  Mouse(MouseButton),
  Pad(PadButton),
}
```

One physical control that can be held down.

## Input

```fun
pub compound Input {
  Vec<str>           names;
  Vec<flag>          now;
  Vec<flag>          before;
  Vec<f32>           axes;
  Vec<ButtonBinding> buttons;
  Vec<AxisBinding>   axis_bindings;
  Vec<LookBinding>   looks;
  // Which gamepad to read.
  i32                gamepad;
  // Stick movement smaller than this reads as zero.
  f32                deadzone;
  // How far the mouse turns a camera, in radians for each unit it moves,
  // and a stick held over, in radians a second.
  f32                mouse_turns;
  f32                stick_turns;
}
```

### Input.action_id

```fun
pub action_id(str action) num
```

The id of `action`, adding it the first time it's named.

### Input.bind

```fun
pub bind(str action, Source source)
```

Holding `source` holds `action`. An action can have many bindings.

### Input.bind_key

```fun
pub bind_key(str action, Key key)
```

### Input.bind_axis

```fun
pub bind_axis(str action, Key neg_key, Key pos_key, PadAxis pad_axis)
```

`action` reads -1 while `neg_key` is held, 1 while `pos_key` is, and
otherwise follows gamepad axis `pad_axis`.

### Input.bind_key_axis

```fun
pub bind_key_axis(str action, Key neg_key, Key pos_key)
```

`action` reads -1 while `neg_key` is held and 1 while `pos_key` is.

### Input.bind_look

```fun
pub bind_look(str action, flag upright, PadAxis pad_axis)
```

`action` turns a camera: by the mouse moving right while it's held, or
`upright` by it moving up, and by gamepad axis `pad_axis`. `axis` reads
how far this frame, in radians.

### Input.look

```fun
pub look(f32 right, f32 down, f32 dt, closure(PadAxis) f32 stick)
```

Reads what turns cameras for a frame `dt` seconds long, the mouse
having moved `right` and `down`, after `update`.

### Input.update

```fun
pub update(closure(Source) flag held, closure(PadAxis) f32 stick)
```

Takes this frame's snapshot through `held`, which says whether a control
is down, and `stick`, which reads a gamepad axis from -1 to 1.

### Input.poll

```fun
pub poll(Gfx g)
```

Takes this frame's snapshot from the keyboard, mouse and gamepad that
`g` reads.

### Input.down

```fun
pub down(str action) flag
```

True while `action` is held.

### Input.pressed

```fun
pub pressed(str action) flag
```

True on the frame `action` went down.

### Input.released

```fun
pub released(str action) flag
```

True on the frame `action` came back up.

### Input.axis

```fun
pub axis(str action) f32
```

`action`'s axis value, from -1 to 1.

### Input.free

```fun
pub free()
```

## input_new

```fun
pub fun input_new() Input
```

## key_axis

```fun
pub fun key_axis(Gfx g, Key plus, Key minus) f32
```

1 while `plus` is held, -1 while `minus` is, 0 for both or neither.
