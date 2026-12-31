<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# geometry.simplify

Simplifying a mesh: taking out vertices one edge at a time, each folded
into a neighbour, choosing the folds that change the surface least, until
few enough triangles are left. How much a fold changes the surface is
measured with quadrics: each vertex keeps the planes of the triangles
around it, and moving it costs its squared distance from them.

Folds only ever move a vertex onto another one already there, so what's
left uses the mesh's own vertices, normals and texture coordinates. The
surface is followed by place, not by vertex: the two sides of a seam,
split so each has its own texture coordinates, move together, each onto
the vertex on its own side. Vertices on an open edge of the surface,
and any the caller locks, never move: clusters simplified together keep
the borders they share with their neighbours, so no cracks open. A mesh
simplified on its own may let its open edges be shortened instead, a
vertex on one only ever sliding along it, as hair's cards need.

## simplify

```fun
pub fun simplify(
  MeshData*  m,
  Vec<num>*  weld,
  Vec<u32>*  indices,
  Vec<flag>* locked,
  num        target,
  f32        max_error,
  Vec<u32>*  out,
  flag       slides = false
) f32
```

Simplifies the triangles `indices` (three vertex numbers each into `m`)
toward `target` triangles. `weld` is `mesh_weld(m)`, telling which
vertices share a place. Never moves a place `locked` holds true for (at
its welded vertex), nor one on an open edge, and never by a fold farther
than `max_error` from the surface; with `slides`, open edges are
shortened too. Writes the triangles left to `out` and returns how far the surface moved: the largest distance error a fold
made.
