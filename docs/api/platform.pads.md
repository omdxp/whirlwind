<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.pads

Gamepads, whatever reads them: `pads_sdl` where SDL is there, which
knows every maker's and can shake, stiffen and light them, else
`pads_glfw`, which only reads. Pads are numbered from 0 in the order
they were plugged in, only real gamepads counted.

## MOST_PADS

```fun
pub const num MOST_PADS = 8;
```

The most read at once.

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
  // The touchpad pressed down, where there is one.
  Touchpad    = 15,
}
```

A gamepad's buttons by where they are on an Xbox one: `A` is the lowest
of the four on the right, a cross on a PlayStation's.

## PAD_BUTTONS

```fun
pub const num PAD_BUTTONS = 16;
```

## PadAxis

```fun
pub enum PadAxis {
  LeftX        = 0,
  LeftY        = 1,
  RightX       = 2,
  RightY       = 3,
  LeftTrigger  = 4,
  RightTrigger = 5,
}
```

A gamepad's axes: sticks from -1 to 1, right and down, and triggers
from 0 to 1.

## PAD_AXES

```fun
pub const num PAD_AXES = 6;
```

## PadKind

```fun
pub enum PadKind {
  Xbox,
  PlayStation,
  Nintendo,
  Other,
}
```

Whose a gamepad is, for what's written on its buttons.

## Pads

```fun
pub shape Pads {
  // Takes in what's pressed, plugged in and pulled out, once a frame.
  refresh();
  // Whether there's a gamepad `pad`.
  present(num pad) flag;
  kind(num pad) PadKind;
  // What it calls itself.
  name(num pad) str;
  down(num pad, PadButton button) flag;
  axis(num pad, PadAxis axis) f32;
  // Shakes it for `seconds`: `low` its heavy motor, felt as a thud, and
  // `high` its light one, a buzz, each from 0 to 1. The next takes over
  // from the last.
  rumble(num pad, f32 low, f32 high, f32 seconds);
  // Shakes its triggers themselves, where they can.
  rumble_triggers(num pad, f32 left, f32 right, f32 seconds);
  // Has its triggers push back, from 0, loose, to 1, stiff, where they
  // can, until told otherwise.
  resist(num pad, f32 left, f32 right);
  // Lights it `color`, where it has a light.
  glow(num pad, Color color);
  close();
}
```

## pad_button_name

```fun
pub fun pad_button_name(PadKind kind, PadButton button) str
```

What `button` is called on a gamepad of `kind`.

## trigger_from

```fun
pub fun trigger_from(f32 raw_axis) f32
```

A trigger as hardware gives it, from -1 at rest to 1, as `PadAxis` has
it.
