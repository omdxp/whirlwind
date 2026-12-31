<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# world.cells

A large world cut into square cells on the ground, and which of them
to keep loaded around any number of viewers: a cell loads once a
viewer comes within the load radius of it, nearest first, and only
unloads once every viewer is a little further than that, so a viewer
pacing along a cell's edge doesn't load and unload it over and over.
Nothing here touches cell data; callers load and free what `update`
decides.

## CellViewer

```fun
pub compound CellViewer {
  f32 x;
  f32 z;
}
```

A viewer's place on the ground.

## CellGrid

```fun
pub compound CellGrid {
  num side;
  f32 size;
  f32 origin_x;
  f32 origin_z;
}
```

`side` by `side` cells, each `size` across, the first's corner at
(`origin_x`, `origin_z`). Cell `x + z * side` is column `x`, row `z`.

### CellGrid.count

```fun
pub count() num
```

### CellGrid.column

```fun
pub column(f32 x) num
```

The column holding `x`, which may be outside the grid.

### CellGrid.row

```fun
pub row(f32 z) num
```

The row holding `z`, which may be outside the grid.

### CellGrid.distance

```fun
pub distance(num cell, CellViewer p) f32
```

How far `p` is from the nearest point of cell `cell`, zero inside it.

## cell_grid

```fun
pub fun cell_grid(num side, f32 size, f32 origin_x, f32 origin_z) CellGrid
```

## CellStreamer

```fun
pub compound CellStreamer {
  CellGrid        grid;
  f32             load_radius;
  // How far past the load radius every viewer must be before a cell
  // unloads.
  f32             hysteresis;
  Vec<flag>       loaded;
  // The cells loaded, in no order.
  Vec<num>        resident;
  // What the last update decided: cells to load, nearest first, and
  // cells to free.
  Vec<num>        to_load;
  Vec<num>        to_unload;
  Vec<CellWanted> wanted;
  // The update each cell was last counted as wanted in, so a cell near
  // two viewers is wanted once.
  Vec<num>        seen;
  num             updates;
}
```

### CellStreamer.free

```fun
pub free()
```

### CellStreamer.is_loaded

```fun
pub is_loaded(num cell) flag
```

### CellStreamer.update

```fun
pub update(Vec<CellViewer>* viewers, num max_loads)
```

Decides what to load and free for `viewers` where they are now:
every loaded cell no viewer is within the load radius plus the
hysteresis of is freed, and of the unloaded cells within the load
radius of some viewer, the `max_loads` nearest are loaded. Both
take effect at once; the lists say what changed.

## cell_streamer_new

```fun
pub fun cell_streamer_new(CellGrid grid, f32 load_radius, f32 hysteresis) CellStreamer
```
