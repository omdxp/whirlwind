<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.vgeometry_vk

Virtual geometry on Vulkan: every virtual mesh's clusters, triangle
corners and vertices kept together in one pool on the GPU, so a frame
picks and draws all of them at once. A compute pass goes over every
cluster of every copy drawn this frame and picks the ones whose detail
suits their distance, inside the view and not wholly facing away; one
indirect draw then draws each picked cluster as an instance, its
triangles pulled straight from the pool, lit like any other mesh.

What's hidden behind something nearer is left out too, in two phases.
The clusters seen last frame are drawn first, laying down most of the
frame's depth; a depth pyramid is built from it, every cluster is
tested against that, and those seen now but not drawn yet are drawn
second. Whether each cluster of each copy was seen is kept for the next
frame, a bit each.

Where the GPU has mesh shaders, one indirect draw gives each picked
cluster a workgroup that places its vertices once and emits its
triangles straight from the page's byte indices. Elsewhere each phase's
picked clusters are expanded into one list of triangle indices and
drawn with a single indexed draw, so a vertex several triangles share
is shaded once; any that don't fit are drawn the plain way, a cluster
an instance.

Where 64-bit atomics allow, picked clusters are drawn into a visibility
buffer instead: each pixel keeps only the nearest triangle's depth and
number, and a pass afterwards shades each pixel once from that, however
many triangles were drawn over it. The camera's clusters a few dozen
pixels across are rasterized into it by a compute shader rather than
the hardware, which spends much of its time on triangles that small.

Shadow cascades pick their own clusters too, before the shadow map is
drawn, by the detail their own texels can show, leaving out what faces
away from the sun.

A virtual mesh's clusters are always on the GPU, but their triangles
are loaded a page at a time (see `virtual_mesh`), within a budget: the
culling shader marks the pages it would draw finer from and those it
draws from, and each frame the pages wanted are loaded and those unused
longest dropped (see `residency`). A page is read on a loader thread,
then placed through a per-frame staging buffer, copied into place at
the start of a frame's culling; until then the coarser clusters above
it are drawn.

## MAX_VIRTUAL_CLUSTERS

```fun
pub const num MAX_VIRTUAL_CLUSTERS = 1 << 21;
```

What the pool holds at most, in clusters, triangle corners and
vertices, across every virtual mesh uploaded.

## MAX_VIRTUAL_CORNERS

```fun
pub const num MAX_VIRTUAL_CORNERS = 1 << 24;
```

## MAX_VIRTUAL_VERTICES

```fun
pub const num MAX_VIRTUAL_VERTICES = 1 << 23;
```

## MAX_PICKED

```fun
pub const num MAX_PICKED        = 1 << 19;
```

Clusters a frame can pick in each phase, and copies of virtual meshes
it can draw.

## MAX_INDICES

```fun
pub const num MAX_INDICES       = 1 << 25;
```

Triangle indices a frame's phases can expand into, together.

## MAX_COPIES

```fun
pub const num MAX_COPIES        = 65535;
```

## MAX_SEEN

```fun
pub const num MAX_SEEN          = 1 << 27;
```

Clusters of copies whose visibility is remembered between frames;
copies past it are tested afresh every frame.

## MAX_VIRTUAL_PAGES

```fun
pub const num MAX_VIRTUAL_PAGES = 1 << 18;
```

Pages of clusters there can be, across every virtual mesh, and what
marks a page not loaded, or a cluster with no children.

## GpuVirtualMesh

```fun
pub compound GpuVirtualMesh {
  num           first_cluster;
  num           cluster_count;
  num           first_page;
  num           page_count;
  Vec3          center;
  f32           radius;
  // Where its clusters came from, in order of their parents' errors;
  // and how far from `center` any of its clusters' parents' spheres
  // reaches, which can be past `radius`, as merged spheres are.
  VirtualPages* source;
  f32           reach;
  // Its bottom level at full detail in the scene's acceleration
  // structures, -1 where rays aren't traced.
  num           blas;
  // Where they aren't, which of the renderer's meshes holds all of it in
  // few triangles, for the light and reflection probes to see; or -1.
  num           light;
}
```

A virtual mesh's place in the pool: its clusters, always there, and
its pages, loaded as needed; and a sphere holding all of it.

## VirtualCopy

```fun
pub compound VirtualCopy {
  GpuVirtualMesh* mesh;
  u32             instance;
  Vec3            center;
  f32             radius;
  f32             scale;
  // How many times finer than plain its clusters are kept.
  f32             detail;
}
```

A copy queued this frame: its mesh, where it is in the frame's
instance buffer, the sphere holding it in the world, how much it's
scaled, and how many times finer than plain its clusters are kept.

## GpuVirtualGeometry

```fun
pub compound GpuVirtualGeometry {
  VkContext*        ctx;
  GpuBuffer         clusters;
  GpuBuffer         corners;
  GpuBuffer         vertices;
  Ranges            cluster_slots;
  Ranges            corner_slots;
  Ranges            vertex_slots;
  // How many clusters, corners and vertices the pool holds: as many as
  // it's meant to, or as one storage buffer binding can on a device
  // allowing fewer.
  num               cluster_room;
  num               corner_room;
  num               vertex_room;
  // The most corners and vertices it may have room for, how many times that's
  // halved and is to be, for coarser geometry to take less, and the bytes of
  // pages its game keeps loaded at most.
  num               most_corners;
  num               most_vertices;
  num               halved;
  num               asked;
  // Frames spent so far making way for less.
  num               made_way;
  num               asked_budget;
  // How many halvings the picture's quality wants, and the corners and
  // vertices of the pages always loaded, which room is never halved under.
  num               wished;
  num               always_corners;
  num               always_vertices;
  // How many times it's been moved, what pages dropped before then took
  // being nobody's.
  num               moves;
  // The clusters picked this frame, each phase's in its own part, and
  // the draws drawing them, written by the culling passes; the draws are
  // host-visible so the counts can be read.
  GpuBuffer         picked;
  GpuBuffer         draw;
  // Whether each cluster of each copy was seen, a bit each.
  GpuBuffer         seen;
  // Expanding picked clusters into indices: its state, the indices, the
  // indexed draws, and the dispatches over each phase's clusters.
  GpuBuffer         expansion;
  GpuBuffer         indices;
  GpuBuffer         indexed_draws;
  GpuBuffer         dispatch_args;
  GpuPipeline       expand_pipe;
  GpuPipeline       indexed_pipe;
  GpuPipeline       indexed_shadow_pipe;
  // Where the GPU has mesh shaders, each picked cluster is drawn whole by a
  // workgroup of one instead, its own vertices placed once, with no
  // expansion: lit, into the visibility buffer, and into a shadow cascade.
  flag              meshes;
  GpuPipeline       mesh_pipe;
  GpuPipeline       mesh_vis_pipe;
  GpuPipeline       mesh_shadow_pipe;
  // Each frame slot's copy of the draws as the frame before it left
  // them, read once the slot's frame is done; and the counts read from
  // it, a phase each.
  GpuBuffer[2]      counts;
  u32[PHASES]       last_counts;
  DepthPyramid*     pyramid;
  // Each frame slot's runs of clusters to test, as (copy, first cluster),
  // a table each for the camera and each cascade; and how many runs each
  // table has this frame.
  GpuBuffer[2]      chunk_buffers;
  num[4]            chunk_counts;
  // Each frame slot's copies.
  GpuBuffer[2]      copy_buffers;
  u64               layout;
  u64               pool;
  u64[2]            sets;
  GpuPipeline       cull_pipe;
  GpuPipeline       draw_pipe;
  // Draws a cascade's picked clusters' depth into the shadow map.
  GpuPipeline       shadow_pipe;
  Vec<VirtualCopy>  copies;
  // The most pixels a cluster's error may cover, and the most shadow
  // map texels: the shadow map is filtered over several texels, which
  // hides more.
  f32               threshold;
  f32               shadow_threshold;
  // Whether what's hidden behind nearer things is left out.
  flag              occlusion;
  // Whether the picked clusters are drawn into a visibility buffer and
  // shaded from it: the buffer, the size it's for, what each frame slot's
  // set has bound, and the pipelines drawing into it and shading from it.
  flag              visibility;
  GpuBuffer         vis;
  u32               vis_width;
  u32               vis_height;
  u64[2]            vis_bound;
  GpuPipeline       vis_pipe;
  GpuPipeline       vis_plain_pipe;
  GpuPipeline       shade_pipe;
  // Whether the camera's smallest clusters are rasterized by a compute
  // shader, and the pipeline doing it.
  flag              software;
  GpuPipeline       raster_pipe;
  // Where each page is loaded, as the shaders read it; and the frames
  // the shaders last wanted and used each page, read back.
  GpuBuffer         page_table;
  GpuBuffer         wanted;
  GpuBuffer         used;
  Ranges            page_slots;
  Vec<PageData>     pages;
  Residency         residency;
  // Whether a page read had no run of free room long enough this frame.
  flag              cramped;
  num               frame;
  // Each frame slot's staging buffer, and this frame's copies out of it
  // into the corners, the vertices and the page table.
  GpuBuffer[2]      staging;
  num               staged;
  Vec<VkBufferCopy> to_corners;
  Vec<VkBufferCopy> to_vertices;
  Vec<VkBufferCopy> to_table;
  // Reads one page at a time: on Windows, reads of one file mustn't
  // overlap.
  // Whether it's said a frame picked more clusters than there's room for.
  flag              told_full;
  // Whether the expansion's state has been cleared once, so the counts
  // copied out of it are a frame's, never what its memory held before.
  flag              expansion_cleared;
  JobSystem*        loader;
  LoaderShared*     shared;
  // Reads back but not placed yet, for want of room this frame; and how
  // many were placed this frame.
  Vec<PageRead>     waiting;
  num               placed;
  // This frame's page table changes, one per page, the last made for a
  // page standing: its number, first corner and first vertex.
  Vec<u32>          table_changes;
}
```

### GpuVirtualGeometry.halve_room

```fun
pub halve_room(num times)
```

Has room for as many pages as there can be, halved `times` over, once
those loaded fit: it's moved there with them. What's always loaded
keeps its room and some to stream into, however often that's halved: a
mesh whose coarsest page had none wouldn't be drawn at all.

### GpuVirtualGeometry.upload

```fun
pub upload(VirtualPages* source) Result<GpuVirtualMesh, str>
```

Places the virtual mesh cut into `source` in the pool: its clusters
on the GPU now, its pages read from `source` as they're wanted, the
coarsest straight away. `source` must outlive the mesh's upload.

### GpuVirtualGeometry.unload

```fun
pub unload(GpuVirtualMesh* m)
```

Gives the pool back what `m` took, once no frame in flight draws it.
Reads of its pages still going are waited for first: they read from
its source.

### GpuVirtualGeometry.set_budget

```fun
pub set_budget(num bytes)
```

The most bytes of pages kept loaded.

### GpuVirtualGeometry.loaded_bytes

```fun
pub loaded_bytes() num
```

Bytes of pages loaded now.

### GpuVirtualGeometry.begin_frame

```fun
pub begin_frame()
```

Starts a frame: this slot's last frame is done, so the counts it
copied are ready, and what the shaders wanted and used lately is
read to decide the pages loaded this frame.

### GpuVirtualGeometry.queue

```fun
pub queue(GpuVirtualMesh* mesh, u32 instance, Vec3 center, f32 radius, f32 scale, f32 detail)
```

Queues a copy of `mesh`, its instance already written at `instance`
in the frame's instance buffer, held in the world by the sphere at
`center` of `radius` and scaled by `scale`.

### GpuVirtualGeometry.placed_count

```fun
pub placed_count() num
```

Pages placed in the pool this frame.

### GpuVirtualGeometry.copy_count

```fun
pub copy_count() num
```

### GpuVirtualGeometry.picked_count

```fun
pub picked_count() num
```

Clusters a recent frame drew for the camera, both phases together.

### GpuVirtualGeometry.shadow_count

```fun
pub shadow_count() num
```

Clusters a recent frame drew into the shadow map, every cascade
together.

### GpuVirtualGeometry.record_shadow_cull

```fun
pub record_shadow_cull(
  u64   frame_set,
  f32   pixels_per_unit,
  u32   width,
  u32   height,
  Vec3  eye,
  Mat4  view_proj,
  Mat4* light_vps,
  num   cascades,
  num   shadow_size,
  num   redraw
) str
```

Records, in the compute pass being recorded, the start of this
frame's picking: its copies written out, every count back to zero,
and each shadow cascade's clusters picked, the `cascades` views at
`light_vps` each `shadow_size` texels across, through frame
descriptor set `frame_set` from a camera
spanning `pixels_per_unit` pixels per unit one unit away, drawing
`width` by `height` pixels. Returns what went wrong, or "".

### GpuVirtualGeometry.record_cull

```fun
pub record_cull(u64 frame_set, f32 pixels_per_unit)
```

Records, in the compute pass being recorded, the first phase of the
camera's picking: the clusters it saw last frame.

### GpuVirtualGeometry.record_occlusion

```fun
pub record_occlusion(
  u64 frame_set,
  f32 pixels_per_unit,
  u64 depth_view,
  u32 width,
  u32 height
)
```

Records, in the compute pass being recorded, the building of the
depth pyramid from depth image `depth_view` (`width` by `height`,
holding what the first phase drew) and the second phase of picking.

### GpuVirtualGeometry.visibility_buffer

```fun
pub visibility_buffer(u32 width, u32 height) u64
```

The visibility buffer for a frame `width` by `height`, made again when
that changes, and bound in the set of the frame slot being recorded,
whose last frame is done. Returns 0 when there's no visibility buffer.

### GpuVirtualGeometry.record_shade

```fun
pub record_shade(u64 frame_set, u64 material_set)
```

Records, into the pass being recorded after both phases have drawn,
the shading of every pixel the visibility buffer holds a triangle at,
with frame descriptor set `frame_set` and material set `material_set`.

### GpuVirtualGeometry.record_draw

```fun
pub record_draw(u64 frame_set, u64 material_set, num phase)
```

Records the draw of phase `phase`'s picked clusters into the pass
being recorded, with frame descriptor set `frame_set` and material set
`material_set`.

### GpuVirtualGeometry.record_shadow_draw

```fun
pub record_shadow_draw(u64 frame_set, num cascade, Mat4 light_vp)
```

Records, in the shadow pass being recorded, the depth of the
clusters cascade `cascade` picked, seen through `light_vp`, into the
part of the shadow map the viewport is set to.

### GpuVirtualGeometry.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

## gpu_virtual_geometry_new

```fun
pub fun gpu_virtual_geometry_new(
  VkContext* c,
  u64        frame_layout,
  u64        material_layout
) Result<GpuVirtualGeometry*, str>
```

Sets up the pool on `c`, drawing with the 3D renderer's frame and
material descriptor set layouts as sets 0 and 1.
