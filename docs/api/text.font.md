<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# text.font

A font baked for drawing: its glyphs rasterized once into one atlas
image, white with coverage in alpha so any color tints it, and each
glyph's place in the atlas, offset from the pen and advance. Text at
other sizes scales the baked glyphs, so bake at about the largest size
a scene draws.

Sizes are em sizes, as type is usually measured: at `size` pixels a
capital letter stands about two thirds of that tall, and a line of text
needs a little more than `size` (`line_height` says how much).

## FIRST_ICON

```fun
pub const num FIRST_ICON = 0xE000;
```

Where the pictures of controls the engine's own typeface has begin, and
how many places they take: a gamepad's buttons and the rest, drawn by
`scripts/font/icons.py` and named by `ui.prompts`.

## ICONS

```fun
pub const num ICONS      = 0x36;
```

## BakedGlyph

```fun
pub compound BakedGlyph {
  num code;
  // Its box in the atlas, in pixels.
  num ax;
  num ay;
  num w;
  num h;
  // From the pen, on the line's top edge, to the box's top-left, and how
  // far it moves the pen: all at the baked size.
  f32 ox;
  f32 oy;
  f32 advance;
}
```

## BakedFont

```fun
pub compound BakedFont {
  // The em size it was baked at, in pixels.
  f32             size;
  // From one line's top to the next's, at the baked size.
  f32             line_height;
  Vec<BakedGlyph> glyphs;
  // Kerning between glyph pairs, at the baked size, by `left * 65536 +
  // right` codepoints; empty when the font has none.
  Vec<num>        kern_keys;
  Vec<f32>        kern_values;
  num             atlas_width;
  num             atlas_height;
  // White, with coverage in alpha.
  u8*             rgba;
}
```

### BakedFont.glyph

```fun
pub glyph(num c) BakedGlyph*
```

The glyph for codepoint `c`, or nil when it wasn't baked.

### BakedFont.kern

```fun
pub kern(num left, num right) f32
```

The pen's adjustment between `left` and `right`, at the baked size.

### BakedFont.width

```fun
pub width(str s, f32 size) f32
```

How wide `s` draws at an em size of `size` pixels.

### BakedFont.free

```fun
pub free()
```

## font_bake

```fun
pub fun font_bake(TtfFont* font, f32 size, TtfFont* icons) BakedFont
```

Bakes `font` at an em size of `size` pixels, the pictures of controls it
hasn't taken from `icons`, which may be nil.

## font_load

```fun
pub fun font_load(str path, f32 size) Result<BakedFont, str>
```

Loads the TrueType font at `path` and bakes it at `size`.
