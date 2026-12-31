<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ui.ui

Immediate-mode widgets for tools, drawn with `Gfx` over a frame: panels
laid out top to bottom, labels, buttons, checkboxes, rows to pick from,
and fields for text and numbers that take typing, or for numbers a drag
sideways. Each frame the tool calls the widgets it shows; a widget says
whether it changed what it edits. Widgets are told apart by an id the
caller gives, which must stay the same from frame to frame.

## Ui

```fun
pub compound Ui {
  Gfx            g;
  // The mouse this frame and last, and its left button.
  f32            mx;
  f32            my;
  f32            last_mx;
  f32            last_my;
  flag           down;
  flag           pressed;
  flag           released;
  // The widget the mouse is pressing, and where the press began; the
  // field being typed into, its text and whether the press became a drag.
  num            active;
  f32            press_x;
  f32            press_y;
  flag           dragging;
  num            focus;
  StringBuilder  edit;
  flag           commit;
  // The panel being laid out: its left edge, width, and the next row's top.
  f32            x;
  f32            y;
  f32            width;
  // The panels drawn this frame, so the mouse over one is the tool's and
  // not the world's.
  Vec<Rectangle> areas;
  // Whether the mouse was over a panel when the frame began, or any
  // widget is being used.
  flag           over;
}
```

### Ui.begin

```fun
pub begin()
```

Starts a frame: reads the mouse, and whether it's over the panels
the last frame drew.

### Ui.end

```fun
pub end()
```

Ends a frame: lets go of the widget pressed once the button is up, and
of a field asked to finish that wasn't drawn to finish itself.

### Ui.wants_mouse

```fun
pub wants_mouse() flag
```

Whether the mouse belongs to the panels this frame, rather than to
whatever is drawn behind them.

### Ui.wants_keys

```fun
pub wants_keys() flag
```

Whether a field is being typed into, so keys are its and not the
tool's shortcuts.

### Ui.mouse_dx

```fun
pub mouse_dx() f32
```

How far the mouse moved this frame.

### Ui.mouse_dy

```fun
pub mouse_dy() f32
```

### Ui.panel

```fun
pub panel(Rectangle r)
```

Draws a panel and lays the widgets after it out inside it, from its
top.

### Ui.space

```fun
pub space(f32 h)
```

Space between widgets.

### Ui.heading

```fun
pub heading(str text)
```

### Ui.label

```fun
pub label(str text)
```

### Ui.button

```fun
pub button(str text) flag
```

### Ui.button_at

```fun
pub button_at(Rectangle r, str text, flag lit) flag
```

A button at `r` rather than in the panel's next row, lit when `lit`.

### Ui.claim

```fun
pub claim(Rectangle r)
```

Counts a rectangle as the panels', so the mouse over it is theirs.

### Ui.next_row

```fun
pub next_row() f32
```

The next row's top, and the bottom of the panel being laid out, for
lists that show only the rows that fit.

### Ui.choice

```fun
pub choice(str text, flag chosen) flag
```

A row that reads as chosen when `chosen`; true when it's clicked.

### Ui.checkbox

```fun
pub checkbox(str text, flag* on) flag
```

A box ticked when `*on`; true when a click changed it.

### Ui.text_field

```fun
pub text_field(str id_name, str text, str* value) flag
```

A field for text: true once a change to `*value` is finished. The new
text is the caller's to free.

### Ui.number_field

```fun
pub number_field(str id_name, str text, f32* value, f32 step) flag
```

A field for a number: dragged sideways it changes by `step` a pixel,
clicked it takes typing. True when `*value` changed this frame.

### Ui.vec_field

```fun
pub vec_field(str id_name, str text, f32* x, f32* y, f32* z, f32 step) flag
```

Three number fields in a row, for x, y and z.

### Ui.fitted

```fun
pub fitted(str text, f32 width) str
```

`text` as it fits in `width` at the widgets' size: whole, or the most
of its end that fits after "...", the end of a path being what tells
one from another.

### Ui.fitted_text

```fun
pub fitted_text(str text, f32 x, f32 y, f32 width, Color c)
```

Draws `text` at `x, y` cut to fit `width`, as `fitted` cuts it.

### Ui.status

```fun
pub status(str text)
```

A line of text at the bottom of the window.

### Ui.free

```fun
pub free()
```

## ui_new

```fun
pub fun ui_new(Gfx g) Ui
```

## ui_id

```fun
pub fun ui_id(str name) num
```

A widget's id from a name, the same each frame.

## rect_has

```fun
pub fun rect_has(Rectangle r, f32 x, f32 y) flag
```

Whether the point lies in `r`.

## number_text

```fun
pub fun number_text(f32 v) str
```

A number as a field shows it: to three places at most, without trailing
zeros.
