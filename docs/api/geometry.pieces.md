<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# geometry.pieces

The loose pieces a mesh is made of, those no triangle joins: a bush's
leaves, above all. Where they're too small to be told apart, fewer and
larger ones look the same.

## mesh_pieces

```fun
pub fun mesh_pieces(MeshData* m, num* count) Vec<num>
```

Which piece each of `m`'s vertices is in, and how many there are.

## mesh_thinned

```fun
pub fun mesh_thinned(MeshData* m, f32* off) MeshData
```

`m` with a quarter of its pieces, each twice the size about its middle,
and in `off` how far one's seen to reach past where it did; with no triangles
when it has too few to spare any.
