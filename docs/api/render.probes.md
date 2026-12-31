<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.probes

Where the light probes are, and which to capture next: a box of probes
`spacing` apart following the camera, snapped to its spacing. Probes
are kept in a wrapping grid, each at its world position's own place
modulo the box's size, so as the box moves only the probes coming into
it need capturing; the rest stay where they are. Each frame a few are
captured, those never captured first, nearest the camera first, then
the least recently captured. Nothing here touches the GPU.

## ProbeGrid

```fun
pub compound ProbeGrid {
  // Probes along x, y and z, and how far apart they are.
  num  nx;
  num  ny;
  num  nz;
  f32  spacing;
  // The world grid position of the box's first corner.
  num  ox;
  num  oy;
  num  oz;
  flag placed;
  // Per stored probe: the world grid position it was captured at, and
  // the frame it was, or -1 when it holds nothing for where it stands.
  num* held_x;
  num* held_y;
  num* held_z;
  num* captured;
  num  frame;
  // Frames left to hurry for, having been put somewhere new.
  num  settling;
}
```

### ProbeGrid.count

```fun
pub count() num
```

### ProbeGrid.slot

```fun
pub slot(num x, num y, num z) num
```

Where the probe at world grid position (`x`, `y`, `z`) is kept.

### ProbeGrid.position

```fun
pub position(num x, num y, num z) Vec3
```

The world position of the probe at grid position (`x`, `y`, `z`).

### ProbeGrid.follow

```fun
pub follow(Vec3 eye)
```

Centres the box on `eye`.

### ProbeGrid.holds

```fun
pub holds(num x, num y, num z) flag
```

True when the probe kept for grid position (`x`, `y`, `z`) was
captured there.

### ProbeGrid.pick

```fun
pub pick(Vec3 eye, Vec3 forward, num count, Vec<num>* out)
```

Picks up to `count` probes of the box to capture this frame, as grid
positions into `out` (three numbers each), and counts the frame.
Probes holding nothing for where they stand go first, nearest `eye`
first, those ahead of a camera looking along `forward` before those
behind it, which count as four times as far; then those captured
longest ago.

### ProbeGrid.captured_at

```fun
pub captured_at(num x, num y, num z)
```

Notes that the probe at grid position (`x`, `y`, `z`) was captured
this frame.

### ProbeGrid.free

```fun
pub free()
```

## probe_grid

```fun
pub fun probe_grid(num nx, num ny, num nz, f32 spacing) ProbeGrid
```
