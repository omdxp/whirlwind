<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# geometry.mesh

Triangle meshes on the CPU: positions, normals and texture coordinates,
eight floats per vertex, and triangles as index triples wound
counter-clockwise seen from outside. Shapes are made here; a backend
uploads them.

## MESH_FLOATS

```fun
pub const num MESH_FLOATS = 8;
```

Floats per vertex: position, normal, texture coordinate.

## MeshData

```fun
pub compound MeshData {
  Vec<f32> vertices;
  Vec<u32> indices;
  // For a skinned mesh, the four joints that move each vertex and how
  // much each does, weights adding up to 1; empty for a rigid one.
  Vec<u16> joints;
  Vec<f32> weights;
  // Shapes it can blend toward, such as a face's expressions: for each
  // of `targets` shapes, for each vertex, how far its position and its
  // normal move at the shape's full weight, six floats.
  num      targets;
  Vec<f32> morphs;
}
```

### MeshData.only

```fun
pub only(Vec<u32>* indices) MeshData
```

The mesh of just the triangles `indices`, holding only the vertices
they use, with all this one says of each.

### MeshData.vertex_count

```fun
pub vertex_count() num
```

How many vertices it holds.

### MeshData.position

```fun
pub position(num v) Vec3
```

Where vertex `v` is.

### MeshData.bounds

```fun
pub bounds(Vec3* lo, Vec3* hi)
```

The corners of the box holding every vertex.

### MeshData.bounding_sphere

```fun
pub bounding_sphere(Vec3* center, f32* radius)
```

A sphere holding every vertex: around the middle of their box, out to
the farthest of them. A point at the origin when there are none.

### MeshData.vertex

```fun
pub vertex(Vec3 p, Vec3 n, f32 u, f32 v) u32
```

Adds a vertex and returns its index.

### MeshData.triangle

```fun
pub triangle(u32 a, u32 b, u32 c)
```

### MeshData.quad

```fun
pub quad(Vec3 a, Vec3 b, Vec3 c, Vec3 d, Vec3 n, f32 uv_scale)
```

Adds a quad from corners `a`, `b`, `c`, `d` going counter-clockwise
seen from the side `n` points to.

### MeshData.tiled_face

```fun
pub tiled_face(Vec3 a, Vec3 b, Vec3 c, Vec3 d, Vec3 n, f32 tile)
```

Adds a face from corners `a`, `b`, `c`, `d` going counter-clockwise
seen from the side `n` points to, `a` to `b` along its bottom edge and
`c` and `d` along its top, its texture coordinates in units of `tile`
across and down, upright, so a texture `tile` across repeats at its
real size.

### MeshData.box

```fun
pub box(Vec3 lo, Vec3 hi, f32 tile)
```

Adds a box from corner `lo` to corner `hi`, its faces' textures in
units of `tile`, as `tiled_face` lays them.

### MeshData.append

```fun
pub append(MeshData* other, Mat4 place)
```

Adds every triangle of `other`, its positions and normals moved by
`place`, its texture coordinates as they are.

### MeshData.skinned

```fun
pub skinned() flag
```

True when joints move its vertices.

### MeshData.free

```fun
pub free()
```

## mesh_new

```fun
pub fun mesh_new() MeshData
```

## mesh_smooth_normals

```fun
pub fun mesh_smooth_normals(MeshData* m)
```

Gives every vertex of `m` the average of the normals of the triangles
that use it, weighted by their area.

## mesh_weld

```fun
pub fun mesh_weld(MeshData* m) Vec<num>
```

For each vertex of `m`, one vertex standing for every vertex in the same
place: the same for the two sides of a seam, where a mesh splits a
vertex to give each side its own texture coordinates or normal. Places
count as the same within a millionth of the mesh's size.

## mesh_cube

```fun
pub fun mesh_cube(f32 size) MeshData
```

A cube `size` across, centered on the origin, flat-shaded.

## river_mesh

```fun
pub fun river_mesh(Vec3* points, num count, f32 width) MeshData
```

A river's surface: a flat ribbon `width` wide along the `count` points
of its middle, in order downstream, facing up. Its texture coordinates
run across it from 0 at its left bank to 1 at its right, and along it in
metres from its source, for water flowing down it to scroll by.

## hair_mesh

```fun
pub fun hair_mesh(
  Vec3* roots,
  Vec3* normals,
  num   count,
  Vec3  comb,
  f32   length,
  f32   width,
  num   segments,
  u32   seed
) MeshData
```

Hair: a strand from each of `count` roots on a scalp, leaving along
the scalp's normal there, combed toward `comb` and falling under its
own weight, `length` long in `segments` pieces. Each strand is a thin
three-sided tube `width` across at the root, tapering to a third of
that at the tip, so it's seen from every side and casts shadows. Its
texture coordinates run around it in u and from 0 at the root to 1 at
the tip in v, the way hair shading takes it to run. `seed` varies each
strand's length and lie.

## eye_mesh

```fun
pub fun eye_mesh(f32 radius, num rings, num segments) MeshData
```

An eyeball `radius` in size, looking along +z, its cornea bulging over
the iris. Its texture coordinates are the front seen straight on, from
0 to 1 across, the iris's middle at the centre; the back half, never
seen, sits on the rim.

## mesh_plane

```fun
pub fun mesh_plane(f32 size, f32 tiles) MeshData
```

A flat square `size` across on the XZ plane, facing up, its texture
coordinates repeating `tiles` times across.

## mesh_turned

```fun
pub fun mesh_turned(Vec<f32>* outline, num segments) MeshData
```

A shape turned about y, as on a lathe: `outline` gives its radius and
height at each step from its bottom up, two floats a step, each step
shaded flat so its edges stay crisp, and `segments` goes around. Close
an end by starting or ending at radius 0.

## mesh_sphere

```fun
pub fun mesh_sphere(f32 radius, num rings, num segments) MeshData
```

A sphere of radius `radius` centered on the origin, `rings` bands from
pole to pole and `segments` around.

## mesh_capsule

```fun
pub fun mesh_capsule(f32 radius, f32 half_height, num rings, num segments) MeshData
```

A capsule standing along y, centered on the origin: two half spheres of
radius `radius` joined by a straight band `2 * half_height` tall.
`rings` bands from pole to pole across both halves (rounded up to even)
and `segments` around.
