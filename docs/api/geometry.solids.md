<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# geometry.solids

What a small round thing bumps into: the triangles of any meshes, and
upright pillars such as trunks and posts, in a grid seen from above so
that only those near it are looked at. For what flies or rolls through a
detailed place without a physics engine's bodies for all of it.

## Solids

```fun
pub compound Solids {
  Vec<f32> corners;
  Vec<f32> pillars;
  // The grid: its first corner, its cells' size and how many each way, and
  // for each where its things start in `held`. A triangle is held by its
  // number, a pillar by its own after all the triangles.
  f32      x0;
  f32      z0;
  f32      cell;
  num      nx;
  num      nz;
  Vec<u32> starts;
  Vec<u32> held;
}
```

### Solids.add_mesh

```fun
pub add_mesh(MeshData* m, Mat4 world)
```

Adds the triangles of `m`, placed by `world`. Call `ready` after the
last of them.

### Solids.add_model

```fun
pub add_model(Model* m, Mat4 world)
```

Adds all of `m`, those of its parts cut into virtual ones in full
detail.

### Solids.add_box

```fun
pub add_box(Vec3 lo, Vec3 hi, Mat4 world)
```

Adds the box from `lo` to `hi`, placed by `world`.

### Solids.add_pillar

```fun
pub add_pillar(Vec3 foot, f32 radius, f32 height)
```

Adds an upright pillar, flat on top.

### Solids.count

```fun
pub count() num
```

### Solids.ready

```fun
pub ready()
```

Lays the grid over everything added.

### Solids.clear_of

```fun
pub clear_of(Vec3 at, f32 within) f32
```

How far `at` is from the nearest thing, or `within` where nothing's as
near as that.

### Solids.push_out

```fun
pub push_out(Vec3 at, f32 radius, Vec3* away) Vec3
```

Where something round, `radius` across its half, ends up for being at
`at`: moved out of whatever it's in, by the shortest way. `away` is
which way that was, of length 1, or nothing where it touched nothing.
What moves more than its radius at a time is to be moved in steps.

### Solids.below

```fun
pub below(Vec3 at, f32 floor) f32
```

The height of the first thing straight down from `at`, or `floor`
where nothing's over that.

### Solids.free

```fun
pub free()
```

## solids_new

```fun
pub fun solids_new(f32 cell) Solids
```

Nothing solid yet, to be kept in cells `cell` metres across.

## nearest_on_triangle

```fun
pub fun nearest_on_triangle(Vec3 p, Vec3 a, Vec3 b, Vec3 c) Vec3
```

Where on the triangle `a`, `b`, `c` is nearest to `p`, by which of its
corners, edges or face `p` is over, after Ericson, "Real-Time Collision
Detection" (2005).
