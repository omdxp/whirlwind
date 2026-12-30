<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# geometry.fracture

Something solid cut into the pieces it breaks into: a box split into
Voronoi cells around points scattered inside it, the same points for
the same seed, so every program cuts it alike. Each piece is the part
of the box nearer its own point than any other, found by cutting the
box with the plane halfway to every other point; that keeps each piece
convex, so physics takes it as a hull.

## Piece

```fun
pub compound Piece {
  Vec3      middle;
  Vec<Vec3> corners;
  MeshData  mesh;
  f32       volume;
}
```

One piece: where its middle sits in the box's own frame, its corners
about that middle, its triangles about it too, and how much of the box
it is.

## fracture

```fun
pub fun fracture(Vec3 half, num count, num seed) Vec<Piece>
```

The pieces a box `half` each way about the origin breaks into: `count`
of them around points scattered by `seed`.

## pieces_free

```fun
pub fun pieces_free(Vec<Piece>* pieces)
```

Lets go of `pieces` and what each holds.
