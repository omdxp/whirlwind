<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ui.saving

The mark in a corner while a game's being kept: its emblem small and flat,
its line drawing itself from one end to the other, running out after
itself and drawing itself again. It comes up when it's told to and goes
by itself.

## SavingMark

```fun
pub compound SavingMark {
  // The line, as a loading screen's: a height of 1 from its foot at y 0,
  // x 0 in the middle, the nearer the brighter by z.
  Vec<Vec3> line;
  Color     ink;
  Tex2D     brush;
  Tex2D     shade;
  // How long it's been up, less than 0 while it isn't.
  f32       age;
  // How long it's to be up in all.
  f32       lasts;
}
```

### SavingMark.show

```fun
pub show()
```

Has it come up, or where it's there already, stay for as many rounds
more: a save that takes a while calls it each frame until it's done.

### SavingMark.share

```fun
pub share() f32
```

How much of it is there, 0 to 1.

### SavingMark.draw

```fun
pub draw(Gfx g, f32 x, f32 y, f32 dt)
```

Draws it round (`x`, `y`), `dt` seconds after the last.

### SavingMark.free

```fun
pub free(Gfx g)
```

## saving_mark

```fun
pub fun saving_mark(Gfx g, Vec<Vec3> line, Color ink = rgba(255, 196, 41, 255)) SavingMark
```

A mark drawn along `line`, which it frees, or a ring where that's empty.
