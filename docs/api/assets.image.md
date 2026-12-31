<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# assets.image

Decoded pictures, as rows of RGBA bytes, whatever file format they came
from.

## Image

```fun
pub compound Image {
  num     width;
  num     height;
  Vec<u8> rgba;
}
```

An image, top row first, four bytes a pixel.

### Image.free

```fun
pub free()
```

### Image.fitted

```fun
pub fitted(num size) Image
```

The whole picture made to fit a square `size` across, in the middle
of it with nothing round it where it isn't square itself: each pixel
the average of what it covers, or the nearest where it's made larger.

## halved

```fun
pub fun halved(Image* img, flag seen) Image
```

`img` at half its width and height, each pixel the average of the four it
covers: of their light where it's `seen`, a colour, and of the numbers
themselves where they're anything else.

## level_count

```fun
pub fun level_count(num width, num height) num
```

How many levels a `width` by `height` image has, halved down to one pixel.

## cutout_levels

```fun
pub fun cutout_levels(Image img, f32 cutoff) Vec<u8>
```

Every level of `img`, whose colours are sRGB's, one after another down to
one pixel, for a surface cut out where alpha falls below `cutoff`. Each
is averaged from the one above, then its alpha is scaled until the cut
keeps as much of it as of the whole image: averaged alone, a leaf's edge
sinks below the cutoff, and a tree goes bare as it's seen from further.
