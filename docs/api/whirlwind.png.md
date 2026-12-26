<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.png

PNG files: reading them into RGBA pixels, and writing RGBA pixels as one.
Reading takes every color type at every bit depth the format allows,
with all five row filters, interlaced or not. Writing leaves
the image data uncompressed unless asked, which is quickest and any PNG
reader opens.

## png_encode

```fun
pub fun png_encode(u8* rgba, num width, num height, num level = 0) Vec<u8>
```

The PNG file for `width` by `height` RGBA pixels, top row first, at
compression `level` from 0, none and quickest, to 9.

## png_write

```fun
pub fun png_write(str path, u8* rgba, num width, num height, num level = 0) flag
```

Writes `width` by `height` RGBA pixels, top row first, to `path` as a PNG
at compression `level`. Returns false when the file can't be written.

## png_decode

```fun
pub fun png_decode(u8* data, num len) Result<Image, str>
```

The image the PNG file in the `len` bytes at `data` holds, or why it
can't be read.

## png_read

```fun
pub fun png_read(str path) Result<Image, str>
```

The image in the PNG file at `path`, or why it can't be read.
