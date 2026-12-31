<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.accel_vk

Acceleration structures for ray queries. Every mesh, streamed terrain cell
and virtual mesh gets a bottom level of its own, built once at full detail
in the frame after it's added and then compacted; each skinned copy drawn
gets one refitted to its pose every frame; and a top level over every
copy drawn this frame is rebuilt every frame, so rays meet the world as
it is now, whether or not the camera sees it. All of it is recorded in one
pass, which the render graph orders after skinning and before anything
traces.

A static bottom level is built with room to spare, its compacted size
written to a query by the same pass. When the frame slot that built it
comes round again that size is known, and it is copied into a structure
of exactly that size, the original freed once no frame in flight uses it.

## MAX_TRACED_BENT

```fun
pub const num MAX_TRACED_BENT = 4096;
```

Skinned copies a frame may bend, and trace: a part of someone each. The
sea's surface takes the slot after theirs, its vertices moving every
frame as theirs do, told from them by a source no mesh has.

## BlasInput

```fun
pub compound BlasInput {
  u64 vertices;
  u64 stride;
  u32 vertex_count;
  u64 indices;
  u32 triangle_count;
}
```

Where a bottom level's triangles are: a vertex every `stride` bytes from
`vertices` with its position in three floats at its start, and 32-bit
indices from `indices`, three a triangle.

## TraceSurface

```fun
pub compound TraceSurface {
  f32[4] color;
  f32[4] emissive;
  f32[4] material;
  f32[4] look;
  f32[4] albedo;
  f32[4] glow;
  // Whether it goes about, as a car or somebody does.
  flag   roams;
}
```

What a ray meeting a copy sees of its surface: its diffuse colour with,
in the fourth, how metallic it is, and what it glows with, both linear,
with its roughness in the fourth; its material's textures, the first of
its five in the array path tracing reads, its normal map's scale, and 1
when it has one; the parameters of its look; and its colour and
metalness, and its glow, with its textures' means, for rays that don't
read textures.

## SceneAccel

```fun
pub compound SceneAccel {
  VkContext*         ctx;
  // What `add` returns indexes, nil once removed.
  Vec<StaticBlas*>   statics;
  Vec<num>           waiting;
  SkinnedBlas[MAX_TRACED_BENT + 1] skinned;
  // For this frame's copies, the first slot left holding each mesh, those
  // used last frame before the rest, and the slots no copy used then, those
  // holding nothing last.
  Map<num, num>      holding;
  Vec<num>           idle;
  // Whether those are this frame's yet.
  flag               sorted;
  Vec<SkinnedJob>    jobs;
  CompactQueries[2]  queries;
  // The same for what's built while loading, outside any frame; and what
  // those waiting hold with what building them takes.
  CompactQueries     loading;
  u64                waiting_size;
  // The top level, how many instances it has room for, and each frame
  // slot's instances, written by the CPU.
  Accel              top;
  num                top_capacity;
  u64                top_scratch;
  GpuBuffer[2]       instance_buffers;
  num                instance_capacity;
  Vec<VkAccelerationStructureInstanceKHR> instances;
  // Each instance's surface and triangles, in the same order, for each
  // frame slot.
  GpuBuffer[2]       surface_buffers;
  Vec<TraceInstance> surfaces;
  // How many instances this frame's top level is built over.
  num                frame_count;
  // Scratch memory for every build a pass records, grown as needed.
  GpuBuffer          scratch;
}
```

### SceneAccel.add

```fun
pub add(BlasInput input, GpuBuffer owned_vertices, GpuBuffer owned_indices) num
```

Adds a bottom level over `input`'s triangles, built by the next pass.
`owned_vertices` and `owned_indices`, when not empty, were made only for
it and are freed with it. Returns its id, or -1 when
there's no memory for it.

### SceneAccel.remove

```fun
pub remove(num id)
```

Removes bottom level `id`, freed once no frame in flight reads it.

### SceneAccel.instance

```fun
pub instance(num id, f32* model, TraceSurface surface)
```

Adds a copy of bottom level `id` placed by column-major `model`, whose
surface rays meeting it see as `surface`. Both faces of its triangles
block rays.

### SceneAccel.instance_skinned

```fun
pub instance_skinned(num source, BlasInput input, f32* model, TraceSurface surface)
```

Adds a skinned copy, bent this frame into `input`'s vertices from the
mesh whose rest vertices start at `source`, placed by `model`.
Refitted when a copy of the same mesh was there lately, built afresh
otherwise.

### SceneAccel.instance_sea

```fun
pub instance_sea(BlasInput input, f32* model, TraceSurface surface)
```

Adds the sea's surface, its vertices moved this frame into `input`'s,
placed by `model`, refitted from frame to frame.

### SceneAccel.instance_count

```fun
pub instance_count() num
```

How many copies this frame's top level holds so far.

### SceneAccel.prepare

```fun
pub prepare() u64
```

Makes sure the top level has room for this frame's copies, before any
pass of the frame is recorded. Returns its handle, which a new one
replaces when it grows; 0 when there's no memory for it.

### SceneAccel.surface_buffer

```fun
pub surface_buffer() u64
```

This frame slot's surfaces and triangles of every instance of the top
level, in its order, for rays to read what they meet from.

### SceneAccel.top_buffer

```fun
pub top_buffer() u64
```

The buffer holding the top level, for the render graph to order its
build before what traces it.

### SceneAccel.record

```fun
pub record()
```

Records this frame's builds: compacting what's ready, every bottom
level waiting and every skinned copy, then the top level over this
frame's copies. Copies added after `prepare` past the room it made are
left out.

### SceneAccel.free

```fun
pub free()
```

## instance_transform

```fun
pub fun instance_transform(f32* model, f32* out)
```

The row-major 3 by 4 transform an instance takes, from a column-major
4 by 4 model matrix.

## scene_accel_new

```fun
pub fun scene_accel_new(VkContext* c) Result<SceneAccel*, str>
```
