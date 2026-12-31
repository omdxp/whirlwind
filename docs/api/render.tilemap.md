<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.tilemap

A grid of tiles drawn from an atlas. Only the tiles inside the camera's
view are drawn, so a map can be far larger than the screen.

## EMPTY

```fun
pub const num EMPTY = -1;
```

No tile: drawn as nothing and never solid.

## Tilemap

```fun
pub compound Tilemap {
  num       width;
  num       height;
  // World units per tile side.
  f32       tile;
  // Atlas cell per tile, row by row, or `EMPTY`.
  Vec<num>  cells;
  // Which atlas cells block movement, indexed by cell.
  Vec<flag> solid;
}
```

### Tilemap.in_bounds

```fun
pub in_bounds(num x, num y) flag
```

### Tilemap.get

```fun
pub get(num x, num y) num
```

The atlas cell at tile `x, y`, or `EMPTY` off the map.

### Tilemap.set

```fun
pub set(num x, num y, num cell)
```

### Tilemap.set_solid

```fun
pub set_solid(num cell, flag blocks)
```

Marks atlas cell `cell` as blocking movement.

### Tilemap.solid_at

```fun
pub solid_at(num x, num y) flag
```

True when tile `x, y` blocks movement. Off the map counts as solid.

### Tilemap.tile_x

```fun
pub tile_x(f32 wx) num
```

The tile column holding world x-coordinate `wx`.

### Tilemap.tile_y

```fun
pub tile_y(f32 wy) num
```

The tile row holding world y-coordinate `wy`.

### Tilemap.blocks

```fun
pub blocks(Vector2 p) flag
```

True when the world point `p` is inside a solid tile.

### Tilemap.world_width

```fun
pub world_width() f32
```

The world size of the whole map.

### Tilemap.world_height

```fun
pub world_height() f32
```

### Tilemap.draw

```fun
pub draw(Gfx g, Atlas* atlas, Cam2D cam) num
```

Draws the tiles `cam` can see. Returns how many were drawn.

### Tilemap.free

```fun
pub free()
```

## tilemap_new

```fun
pub fun tilemap_new(num width, num height, f32 tile) Tilemap
```

An empty `width` by `height` map of `tile`-sized tiles.
