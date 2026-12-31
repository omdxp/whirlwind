<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# text.raster

Fills outlines into anti-aliased coverage: each pixel gets how much of
it the shape covers, 0 to 255. Each segment adds the area it sweeps to
the pixels it crosses; a running sum along each row then turns those
into coverage. Overlapping shapes and holes come out right because a
segment counts up or down by the way it runs.

## Raster

```fun
pub compound Raster {
  num      width;
  num      height;
  // Area added per pixel, with room past the end for a last write.
  Vec<f32> acc;
}
```

### Raster.line

```fun
pub line(f32 x0, f32 y0, f32 x1, f32 y1)
```

Adds the line from `x0, y0` to `x1, y1`, pixels, y down.

### Raster.fill

```fun
pub fill(Vec<Segment>* segs)
```

Adds every segment of `segs`.

### Raster.coverage

```fun
pub coverage(u8* out)
```

The coverage of each pixel, row by row, 0 to 255, into `out`, which
holds `width * height` bytes.

### Raster.free

```fun
pub free()
```

## raster_new

```fun
pub fun raster_new(num width, num height) Raster
```
