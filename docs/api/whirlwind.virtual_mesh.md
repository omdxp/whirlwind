<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.virtual_mesh

Virtualized geometry: a mesh kept as clusters at many levels of detail
at once, so each part of it can be drawn as finely as it's seen and no
finer, near parts in full and far ones coarse, with no seams between.

Built level by level: the clusters of a level are put in small groups of
neighbours, each group's triangles simplified to half with its border to
other groups kept in place, and the result cut into the next level's
clusters. A group's clusters and the coarser ones made from them carry
the same error and bounds, as the children's parent error and the new
clusters' own, so either all of one or all of the other is drawn:
borders match on both sides of every choice.

Each frame, a cluster is drawn when its own error, as seen from the eye,
is small enough but its parent's isn't (`VirtualMesh.drawn`). Errors grow
and bounds widen going up, so exactly one cluster on every path from full
detail to the coarsest is chosen.

Clusters are loaded a page at a time, a page being the clusters one
group was made of; the clusters made from a group know it as their
child page. The clusters never grouped, the coarsest, make the last
page. A cluster whose children's page isn't loaded is drawn in their
place, so whatever is loaded, the parents of what's loaded being
loaded too, a complete surface is drawn.

## GROUP_SIZE

```fun
pub const num GROUP_SIZE = 4;
```

Clusters put together to be simplified at once.

## VirtualMesh

```fun
pub compound VirtualMesh {
  ClusterSet set;
  num levels;
  // Pages in all; the last holds the coarsest clusters.
  num page_count;
}
```

### VirtualMesh.cluster_count

```fun
pub cluster_count() num
```

### VirtualMesh.drawn

```fun
pub drawn(num i, DetailView* view) flag
```

True when cluster `i` is the one to draw for its part of the mesh,
seen from `view`, with every page loaded.

### VirtualMesh.drawn_loaded

```fun
pub drawn_loaded(num i, DetailView* view, Vec<flag>* loaded) flag
```

True when cluster `i` is the one to draw for its part of the mesh,
seen from `view`, with only the pages marked in `loaded` there (all
of them when nil): one loaded whose parent is too coarse, and whose
own error is small enough or whose children aren't loaded to be
drawn instead. The parents of every loaded page must be loaded too.

### VirtualMesh.parent_pages

```fun
pub parent_pages(num page, Vec<num>* out)
```

The pages holding the clusters made from page `page`'s clusters,
added to `out`: those that must be loaded before it is.

### VirtualMesh.free

```fun
pub free()
```

## DetailView

```fun
pub compound DetailView {
  Vec3 eye;
  f32 pixels_per_unit;
  f32 threshold;
}
```

How a view judges detail: where it looks from, how many pixels a unit
spans one unit away (the screen's height over twice the tangent of half
the vertical field of view), and the most pixels a cluster's error may
cover.

## projected_error

```fun
pub fun projected_error(DetailView* view, f32 error, Vec3 center, f32 radius) f32
```

How many pixels `error` covers seen from `view` over the sphere at
`center` of `radius`; huge from inside the sphere, 0 for no error.

## virtual_mesh

```fun
pub fun virtual_mesh(MeshData* m) VirtualMesh
```

Builds the levels of detail of `m`.
