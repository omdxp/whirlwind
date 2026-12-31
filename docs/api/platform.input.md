<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.input

Input actions: game code asks about "jump" or "move_x", and bindings map
those names to keys, mouse buttons and gamepad controls. Each frame takes
one snapshot of the hardware, so `pressed` and `released` see the same
state everywhere in that frame. The player can be given other controls
for any of them while it runs.

## MOUSE_TURNS

```fun
pub const f32 MOUSE_TURNS  = 0.0018;
```

How far the mouse turns a camera for each unit it moves, in radians, and
a stick held over in a second, before the player changes either.

## STICK_TURNS

```fun
pub const f32 STICK_TURNS  = 2.4;
```

## ToldAction

```fun
pub compound ToldAction {
  str action;
  str label;
}
```

An action the player may choose controls for, and what it's called.

## Input

```fun
pub compound Input {
  Vec<str>           names;
  Vec<flag>          now;
  Vec<flag>          before;
  Vec<f32>           axes;
  // How far each is pushed, from 0 to 1, for what's bound to a stick or a
  // trigger.
  Vec<f32>           amounts;
  Vec<ButtonBinding> buttons;
  Vec<AxisBinding>   axis_bindings;
  Vec<LookBinding>   looks;
  // The actions a player's shown, in order, and what everything was bound
  // to before they changed any.
  Vec<ToldAction>    told;
  Vec<ButtonBinding> usual;
  // Which gamepad to read, or -1 for whichever was last touched; the one
  // read, and whether it's what was last played with, rather than the
  // keyboard and mouse.
  num                gamepad;
  num                pad;
  flag               by_pad;
  // Stick movement smaller than this reads as zero.
  f32                deadzone;
  // How far the mouse turns a camera, in radians for each unit it moves,
  // and a stick held over, in radians a second.
  f32                mouse_turns;
  f32                stick_turns;
  // Whether looking up is down, and how hard gamepads shake, from 0, not
  // at all.
  flag               upside_down;
  f32                shakes;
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

### Input.tell

```fun
pub tell(str action, str label)
```

Shows the player `action` as `label` among those they may choose
controls for.

### Input.is_as_usual

```fun
pub is_as_usual(str action, flag pads) flag
```

Whether `action` has what `as_usual` would give it, on pads or else on
keys and the mouse.

### Input.keep_as_usual

```fun
pub keep_as_usual()
```

Has what's bound now be what `as_usual` puts back.

### Input.as_usual

```fun
pub as_usual()
```

### Input.rebind

```fun
pub rebind(str action, Source source)
```

Has `source` hold `action` in place of every control of its own kind,
a gamepad's or the keyboard's and mouse's, and takes it from any other
action it held.

### Input.leave_unbound

```fun
pub leave_unbound(str action, flag pads)
```

Leaves `action` with nothing, on a gamepad or on the keyboard and
mouse.

### Input.bound

```fun
pub bound(str action, flag pads) Option<Source>
```

The first control holding `action`, on a gamepad or off one.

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

### Input.any_held

```fun
pub any_held(flag pads, closure(Source) flag held, closure(PadAxis) f32 stick) Option<Source>
```

The first control held down there is, a gamepad's or any other, for a
player choosing one.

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

### Input.touched

```fun
pub touched(Gfx g, flag pads) Option<Source>
```

The control the player holds down now, on a gamepad or off one.

### Input.written

```fun
pub written(Gfx g, str action) str
```

What `action` is asked for by, as it's written on whatever's being
played with, or "" for nothing.

### Input.pad_kind

```fun
pub pad_kind(Gfx g) PadKind
```

Whose gamepad is read.

### Input.shake

```fun
pub shake(Gfx g, f32 low, f32 high, f32 seconds)
```

Shakes the gamepad being played with, if one is, as hard as the player
has it.

### Input.amount

```fun
pub amount(str action) f32
```

How far `action` is pushed, from 0 to 1: all the way by a key, and as
far as it goes by a stick or a trigger.

### Input.between

```fun
pub between(str less, str more) f32
```

From -1 while `less` is held to 1 while `more` is.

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
