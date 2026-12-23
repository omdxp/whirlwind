<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.terrain

Rolling ground for a large world: heights from fractal noise, the same
at any point on every machine, and meshes of square tiles of it. A
tile's positions and normals come from the height function at world
coordinates, never from its own triangles, so neighbouring tiles meet
without cracks or lighting seams.

## NORMAL_STEP

```fun
pub const f32 NORMAL_STEP = 2;
```

How far apart the heights a normal is worked out from are, the same for
every tile so a fine one and a coarse one light their shared edge alike.

## Terrain

```fun
pub compound Terrain {
  num seed;
  // How high the hills rise and dip, about.
  f32 height;
  // How far apart the broadest hills are.
  f32 scale;
  num octaves;
}
```

### Terrain.height_at

```fun
pub height_at(f32 x, f32 z) f32
```

### Terrain.normal_at

```fun
pub normal_at(f32 x, f32 z, f32 step) Vec3
```

The ground's normal at (`x`, `z`), from the heights `step` to each
side.

### Terrain.tile

```fun
pub tile(f32 x0, f32 z0, f32 size, num quads, f32 skirt) MeshData
```

The square of ground `size` across with its corner at (`x0`, `z0`),
`quads` quads a side, positioned relative to its centre so it is
drawn moved there. Texture coordinates run 0 to 1 across it. A
`skirt` above zero hangs a wall that deep down from every edge, so a
coarser tile beside it leaves no gap to see through.

### Terrain.samples

```fun
pub samples(f32 x0, f32 z0, f32 size, num quads) Vec<f32>
```

The heights of the same square of ground `tile` makes, `quads` + 1 a
side, row after row going +z, each row going +x: what a heightfield
collider takes, its first height at (`x0`, `z0`).

## terrain_new

```fun
pub fun terrain_new(num seed, f32 height, f32 scale, num octaves) Terrain
```
