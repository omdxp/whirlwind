<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# geometry.cluster

Cutting a mesh into clusters: patches of at most `CLUSTER_TRIANGLES`
triangles over at most `CLUSTER_VERTICES` vertices, each with a bounding
sphere and a cone of its normals. Clusters are what virtualized geometry
culls, picks detail by and draws.

A cluster grows over shared edges: the next triangle is the unused
neighbour adding the fewest new vertices, the one nearest the cluster's
middle on a tie, so clusters come out round and share their vertices
well. The next cluster starts beside the last, keeping neighbours close.

## CLUSTER_TRIANGLES

```fun
pub const num CLUSTER_TRIANGLES = 124;
```

## CLUSTER_VERTICES

```fun
pub const num CLUSTER_VERTICES  = 128;
```

## NO_PARENT

```fun
pub const f32 NO_PARENT         = 1e30;
```

The parent error of a cluster nothing coarser was made from.

## Cluster

```fun
pub compound Cluster {
  // Its vertices, as mesh vertex numbers, in `ClusterSet.vertices`.
  num  first_vertex;
  num  vertex_count;
  // Its triangles, three numbers each counting into its own vertices, in
  // `ClusterSet.triangles`.
  num  first_triangle;
  num  triangle_count;
  Vec3 center;
  f32  radius;
  // The average way its triangles face, and the sine of the widest angle
  // any strays from it; above 1 when they spread too wide to cull by.
  Vec3 axis;
  f32  spread;
  // How far its surface may be from the full-detail mesh, measured over
  // the sphere given; 0 at full detail.
  f32  error;
  Vec3 error_center;
  f32  error_radius;
  // The same for the coarser clusters made from it, `NO_PARENT` when
  // there are none.
  f32  parent_error;
  Vec3 parent_center;
  f32  parent_radius;
  // How many times simplified: 0 at full detail.
  num  level;
  // The most its surface may be from the full-detail mesh: `error` is the
  // largest any one level moved it, this what all of them may add up to.
  f32  off;
  // The page it's loaded in, and the page of the clusters it was made
  // from, -1 when it's at full detail; see `virtual_mesh`.
  num  page;
  num  child_page;
}
```

### Cluster.stands_for

```fun
pub stands_for(f32 within) flag
```

Whether it's the one to stand for its part of the mesh where a surface
may stray by `within`, the same for every part.

### Cluster.backfacing

```fun
pub backfacing(Vec3 eye) flag
```

True when every triangle in it faces away from `eye`, so none of it
can be seen from there.

## ClusterSet

```fun
pub compound ClusterSet {
  Vec<Cluster> clusters;
  Vec<u32>     vertices;
  Vec<u8>      triangles;
}
```

### ClusterSet.corner

```fun
pub corner(Cluster* c, num t, num corner) u32
```

The mesh vertex number of corner `corner` (0 to 2) of triangle `t` of
cluster `c`.

### ClusterSet.free

```fun
pub free()
```

## mesh_clusters

```fun
pub fun mesh_clusters(MeshData* m) ClusterSet
```

Cuts `m` into clusters.

## clusters_of

```fun
pub fun clusters_of(MeshData* m, Vec<u32>* tris, ClusterSet* out)
```

Cuts the triangles `tris` (three vertex numbers each into `m`) into
clusters added to `out`.
