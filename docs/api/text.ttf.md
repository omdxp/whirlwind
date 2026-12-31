<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# text.ttf

Reading TrueType fonts: which glyph draws a character, how far each one
moves the pen, and each glyph's outline as straight segments ready to
fill. Only TrueType outlines (the `glyf` table) are read; a font made of
PostScript outlines (`CFF`) is refused with a reason.

Font units are as the font stores them, `units_per_em` to the em; y
goes up from the baseline.

## Segment

```fun
pub compound Segment {
  f32 x0;
  f32 y0;
  f32 x1;
  f32 y1;
}
```

One straight piece of a glyph's outline, in whatever units it was asked
for. Filled shapes are the inside of all of them together.

## TtfFont

```fun
pub compound TtfFont {
  Vec<u8> data;
  num     glyf;
  num     loca;
  num     hmtx;
  // The character map subtable read, and its format: 4 or 12.
  num     cmap;
  num     cmap_format;
  num     units_per_em;
  // Above and below the baseline (descent is negative), and the gap
  // between lines, in font units.
  num     ascent;
  num     descent;
  num     line_gap;
  num     num_hmetrics;
  num     num_glyphs;
  flag    long_loca;
  // GPOS, for kerning; 0 when the font has none.
  num     gpos;
}
```

### TtfFont.glyph_index

```fun
pub glyph_index(num c) num
```

The glyph that draws codepoint `c`, or 0 (the font's "missing" glyph).

### TtfFont.advance

```fun
pub advance(num g) num
```

How far glyph `g` moves the pen, in font units.

### TtfFont.bounds

```fun
pub bounds(num g, num* x0, num* y0, num* x1, num* y1) flag
```

Glyph `g`'s box in font units; false for a glyph with no outline,
such as a space.

### TtfFont.outline

```fun
pub outline(num g, f32 scale, f32 dx, f32 dy, Vec<Segment>* out)
```

Adds glyph `g`'s outline to `out` as straight segments, each font unit
`scale` of a unit there, y flipped to grow downward and shifted by
`dx, dy`. Curves are cut finely enough to look smooth at that scale.

### TtfFont.kerning

```fun
pub kerning(num left, num right) num
```

How much further apart (negative: closer) glyphs `left` and `right`
sit when side by side, in font units, from the font's `kern` feature.

### TtfFont.free

```fun
pub free()
```

## ttf_parse

```fun
pub fun ttf_parse(Vec<u8> data) Result<TtfFont, str>
```

Reads a TrueType font from its bytes, keeping them.

## ttf_load

```fun
pub fun ttf_load(str path) Result<TtfFont, str>
```

Reads the TrueType font at `path`.
