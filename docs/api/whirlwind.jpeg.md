<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.jpeg

JPEG files: reading them into RGBA pixels. Baseline, extended and
progressive Huffman-coded files at 8 bits a sample are read, grey or
YCbCr (or RGB, when an Adobe marker says so), at any chroma sampling and
with restart markers. Arithmetic-coded, lossless, 12-bit and CMYK files
are refused.

## jpeg_decode

```fun
pub fun jpeg_decode(u8* data, num len) Result<Image, str>
```

The image the JPEG file in the `len` bytes at `data` holds, or why it
can't be read.

## jpeg_read

```fun
pub fun jpeg_read(str path) Result<Image, str>
```

The image in the JPEG file at `path`, or why it can't be read.
