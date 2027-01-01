<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# geometry.coarsen

A mesh made coarser by drawing its vertices together: those in one cell
of a grid become one, at their middle, and triangles left with no area
go. Unlike simplifying edge by edge it takes on what's made of many
loose pieces, whose smallest then vanish, and opens no cracks; but it
keeps no outline finer than a cell, so it's for what's only seen small.

## mesh_coarsened

```fun
pub fun mesh_coarsened(MeshData* m, f32 size) MeshData
```

`m` with its vertices drawn together in cells `size` wide.
