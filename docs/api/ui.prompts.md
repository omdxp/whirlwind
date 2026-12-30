<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ui.prompts

The controls as the player has them in their hands, drawn as pictures
in a line of text: a gamepad's own buttons, the mouse, or a key with its
name on it. They follow what's being played with, from one frame to the
next, and what each action is bound to.

## icon_of

```fun
pub fun icon_of(Source s, PadKind kind) num
```

The picture of `s` on a gamepad of `kind`, or -1 where it's written, as
a key is.

## control_width

```fun
pub fun control_width(Gfx g, Option<Source> bound, PadKind kind, f32 size) f32
```

How wide `bound` is drawn by `draw_control`.

## draw_control

```fun
pub fun draw_control(
  Gfx            g,
  Option<Source> bound,
  PadKind        kind,
  f32            x,
  f32            y,
  f32            size,
  u8             alpha
) f32
```

Draws control `bound` on the line of text `size` tall whose top is at
`y`, as it is on a gamepad of `kind`, `alpha` of it there; returns how
wide that is.

## draw_asked

```fun
pub fun draw_asked(Gfx g, Input* in, str action, f32 x, f32 y, f32 size, u8 alpha) f32
```

Draws what `action` is asked for by on what's being played with; returns
how wide that is, 0 where nothing asks for it.

## Prompts

```fun
pub compound Prompts {
  Gfx         gfx;
  Input*      input;
  PadKind     kind;
  f32         size;
  Vec<Prompt> all;
}
```

A line of controls and what each does.

### Prompts.add

```fun
pub add(str action, str does)
```

Adds what asks for `action`, which `does` that; nothing where nothing
asks for it.

### Prompts.add_all

```fun
pub add_all(str* actions, num count, str does)
```

Adds what asks for each of `count` `actions`, up to four, that do one
thing together, as four ways to move do: one stick where a stick has
them all.

### Prompts.add_look

```fun
pub add_look(str does)
```

Adds what turns the camera.

### Prompts.add_stick

```fun
pub add_stick(flag left, str does)
```

Adds one of a gamepad's sticks, the left or the right, whichever way
it's pushed.

### Prompts.add_wheel

```fun
pub add_wheel(str does)
```

Adds the mouse's wheel, while it's a mouse that's played with.

### Prompts.width

```fun
pub width() f32
```

How wide it's drawn.

### Prompts.draw

```fun
pub draw(f32 x, f32 y, f32 share)
```

Draws it from (`x`, `y`), `share` of it there.

### Prompts.free

```fun
pub free()
```

## prompts

```fun
pub fun prompts(Gfx g, Input* in, f32 size) Prompts
```
