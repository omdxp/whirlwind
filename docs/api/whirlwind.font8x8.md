<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.font8x8

The 8x8 bitmap font Whirlwind draws text with, for code points 0 to 127.
Each glyph is 8 rows, top first; bit 0 of a row is its leftmost pixel.
From Daniel Hepper's font8x8 (public domain), based on IBM's public
domain VGA fonts.

## FONT_GLYPH_SIZE

```fun
pub const num FONT_GLYPH_SIZE = 8;
```

## font8x8

```fun
pub u8[1024] font8x8
```

Rows of glyph `c` start at `c * 8`.
