<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.triangle_set

Some of a mesh's triangles, renumbered over just the vertices they use,
with which triangles use each vertex: what working on part of a mesh
(cutting it into clusters, simplifying it) needs, sized to the part and
not to the whole mesh.

## TriangleSet

```fun
pub compound TriangleSet {
  // Three vertex numbers each, counting into `global`.
  Vec<u32> tris;
  // Each vertex's number in the mesh.
  Vec<num> global;
  // Which triangles use each vertex: vertex v's are
  // `uses[starts[v] .. starts[v + 1]]`.
  Vec<num> starts;
  Vec<num> uses;
}
```

### TriangleSet.vertex_count

```fun
pub vertex_count() num
```

### TriangleSet.triangle_count

```fun
pub triangle_count() num
```

### TriangleSet.corner

```fun
pub corner(num t, num k) num
```

Corner `k` (0 to 2) of triangle `t`.

### TriangleSet.position

```fun
pub position(MeshData* m, num v) Vec3
```

Where vertex `v` is in `m`.

### TriangleSet.rebuild_uses

```fun
pub rebuild_uses()
```

Finds again which triangles use each vertex, after `tris` changed.

### TriangleSet.write_global

```fun
pub write_global(Vec<u32>* out)
```

The mesh's triangles, back in its own vertex numbers, added to `out`.

### TriangleSet.free

```fun
pub free()
```

## triangle_set

```fun
pub fun triangle_set(Vec<u32>* indices) TriangleSet
```

The triangles `indices` (three mesh vertex numbers each), renumbered.
