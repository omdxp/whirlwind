<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# core.types

The plain value types every part of Whirlwind shares: a 2D vector, a
rectangle and a color. Their layouts match the C libraries Whirlwind
binds, so the same values pass straight through to them.

## Vector2

```fun
pub compound Vector2 {
  f32 x;
  f32 y;
}
```

A 2D vector, in pixels unless said otherwise.

## Color

```fun
pub compound Color {
  u8 r;
  u8 g;
  u8 b;
  u8 a;
}
```

An RGBA color, one byte per channel.

## Rectangle

```fun
pub compound Rectangle {
  f32 x;
  f32 y;
  f32 width;
  f32 height;
}
```

An axis-aligned rectangle.

### Rectangle.overlaps

```fun
pub overlaps(Rectangle other) flag
```

Whether the two share any ground.
