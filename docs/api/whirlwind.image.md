<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.image

Decoded pictures, as rows of RGBA bytes, whatever file format they came
from.

## Image

```fun
pub compound Image {
  num width;
  num height;
  Vec<u8> rgba;
}
```

An image, top row first, four bytes a pixel.

### Image.free

```fun
pub free()
```
