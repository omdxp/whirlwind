<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.math

2D vector math on `Vector2`, the vector every part of Whirlwind
drawing calls.

## vec2

```fun
pub fun vec2(f32 x, f32 y) Vector2
```

A vector from its two components.

### Vector2.add

```fun
pub add(Vector2 o) Vector2
```

The component-wise sum.

### Vector2.sub

```fun
pub sub(Vector2 o) Vector2
```

The component-wise difference.

### Vector2.scale

```fun
pub scale(f32 s) Vector2
```

Both components times `s`.

### Vector2.length

```fun
pub length() f32
```

The length.
