<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.lettering

Letters as shapes: a font's outlines filled in with triangles, flat as
text is, for words standing in a world, where light meets them as it
does everything else.

## mesh_letter

```fun
pub fun mesh_letter(TtfFont* font, num code) MeshData
```

The character `code` of `font` filled in, an em the size of 1: x to the
right from where the letter before it ends, y up from the line it stands
on, facing +z. A band of four-sided faces between each two heights its
outline has corners at. Nothing for a space, or a character the font
doesn't have.
