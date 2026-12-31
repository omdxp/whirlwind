<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.controls

The controls a game's actions can be bound to: keys, mouse buttons,
gamepad buttons, and a stick or trigger pushed one way. Each has a name
to show the player, as their own keyboard or gamepad has it, and one to
save, the same for everyone.

## PadPush

```fun
pub enum PadPush {
  LeftStickLeft   = 0,
  LeftStickRight  = 1,
  LeftStickUp     = 2,
  LeftStickDown   = 3,
  RightStickLeft  = 4,
  RightStickRight = 5,
  RightStickUp    = 6,
  RightStickDown  = 7,
  LeftTrigger     = 8,
  RightTrigger    = 9,
}
```

A gamepad's stick or trigger pushed one way.

## PAD_PUSHES

```fun
pub const num PAD_PUSHES = 10;
```

## Source

```fun
pub enum Source {
  Key(Key),
  Mouse(MouseButton),
  Pad(PadButton),
  Push(PadPush),
}
```

One physical control that can be held down.

## NAMED_KEYS

```fun
pub const num NAMED_KEYS = 83;
```

## key_name

```fun
pub fun key_name(Key key) str
```

## push_name

```fun
pub fun push_name(PadKind kind, PadPush push) str
```

What `push` is called on a gamepad of `kind`.

## same_source

```fun
pub fun same_source(Source a, Source b) flag
```

Whether `a` and `b` are the same control.

## on_pad

```fun
pub fun on_pad(Source s) flag
```

Whether `s` is on a gamepad.

## source_name

```fun
pub fun source_name(Source s, PadKind kind) str
```

What `s` is called, on a gamepad of `kind` when it's on one.

## source_code

```fun
pub fun source_code(Source s) str
```

`s` as it's saved, whoever's gamepad it was bound on; the caller's to
free.

## source_of

```fun
pub fun source_of(str code) Option<Source>
```

The control `source_code` made `code` of.

## push_axis

```fun
pub fun push_axis(PadPush push) PadAxis
```

The axis `push` is along, and the way along it.

## push_way

```fun
pub fun push_way(PadPush push) f32
```

## pushed

```fun
pub fun pushed(PadPush push, f32 value, f32 deadzone) f32
```

How far `value` of an axis is pushed the way `push` goes, from 0 where
it's within `deadzone` of rest to 1.

## SOURCES

```fun
pub const num SOURCES = NAMED_KEYS + MOUSE_BUTTONS + PAD_BUTTONS + PAD_PUSHES;
```

The `i`th control there is, of all `SOURCES`.

## source_at

```fun
pub fun source_at(num i) Source
```
