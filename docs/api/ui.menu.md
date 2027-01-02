<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ui.menu

A full-screen menu, played with a gamepad, the keyboard or the mouse
alike: rows down the screen, one of them chosen, each something to do, a
value to change or a control to bind. The one showing it calls for its
rows each frame, and each says what was done to it.

## MenuKeys

```fun
pub compound MenuKeys {
  num  down;
  num  right;
  num  page;
  flag accept;
  flag back;
  flag reset;
  flag pause;
  f32  x;
  f32  y;
  flag moved;
  flag clicked;
  flag held;
  f32  wheel;
}
```

What the player asks of a menu in a frame: rows down and steps right,
up and left being less than 0; and where the mouse is, which says
nothing until it's moved.

## MenuPilot

```fun
pub compound MenuPilot {
  Input input;
  f32   down_for;
  f32   right_for;
  f32   x;
  f32   y;
}
```

Reads what's asked of a menu, a way that's held asked for again and
again.

### MenuPilot.read

```fun
pub read(Gfx g, f32 dt) MenuKeys
```

### MenuPilot.free

```fun
pub free()
```

## menu_pilot

```fun
pub fun menu_pilot() MenuPilot
```

## Menu

```fun
pub compound Menu {
  Gfx       gfx;
  MenuKeys  keys;
  Color     accent;
  // The rows' place on screen, and how tall their writing is.
  Rectangle area;
  f32       size;
  // The row chosen, how many there were last frame and have been so far
  // this one, and how far they've slid up, in rows.
  num       at;
  num       rows;
  num       counted;
  f32       slid;
  // The slider being dragged, or -1, and which of a row's two controls is
  // chosen.
  num       dragged;
  num       column;
  // What the chosen row says it does.
  str       help;
  // Whether anything was done this frame, for a sound or a shake.
  flag      ticked;
}
```

### Menu.begin

```fun
pub begin(MenuKeys keys, Rectangle area, f32 size, f32 dt)
```

Starts a frame of rows in `area`, written `size` tall.

### Menu.end

```fun
pub end()
```

### Menu.turn_page

```fun
pub turn_page()
```

Begins another page, its first row chosen.

### Menu.item

```fun
pub item(str label, str help) flag
```

Something to do; true once it's chosen and asked for.

### Menu.line

```fun
pub line(str label, str value, str help)
```

Something only to read, `value` at its end, smaller where there's too
little room beside the label.

### Menu.value

```fun
pub value(str label, str value, num place, num count, str help, Vec<str>* names = nil) num
```

One of `count` values to go through, the one at `place`, written
`value`: how many steps on it's asked to go, or back. There's a tick
under it for each, which goes straight there when clicked, and says what
it is, by `names`, as the mouse goes over it.

### Menu.slider

```fun
pub slider(str label, str value, f32 share, str help, f32* to) num
```

A value along a line, `share` of the way: how many steps it's asked to
go, with where it's dragged to in `to`, or -1.

### Menu.controls

```fun
pub controls(str label, Option<Source> first, Option<Source> second, PadKind kind, str help) num
```

Two controls an action has, one off a gamepad and one on: 1 or 2 when
either's asked to be chosen again, 0 otherwise.

## menu_new

```fun
pub fun menu_new(Gfx g) Menu
```
