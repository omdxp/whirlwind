<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.pyramid_vk

A depth pyramid on Vulkan, for occlusion culling: a chain of levels,
each holding the farthest depth under each of its texels, built from
the frame's depth image by a compute shader a level at a time. Its
first level is the largest power of two no bigger than the frame, so
each level below is exactly half the one above. A test of anything's
bounds reads the level where those bounds cover a texel or two, and
whatever lies wholly behind the depth found there can't be seen.

The pyramid stays in the general layout, written and read by compute
shaders, so it needs no layout changes of its own.

## PYRAMID_MAX_LEVELS

```fun
pub const num PYRAMID_MAX_LEVELS = 16;
```

The most levels a pyramid has: enough for a frame 32768 texels across.

## DepthPyramid

```fun
pub compound DepthPyramid {
  VkContext*  ctx;
  GpuImage    image;
  // A view of each level alone, for writing it and reading it to make
  // the next.
  u64[16]     level_views;
  u64         sampler;
  // Building: a set per frame slot and level, holding what the level is
  // made from and the level itself.
  u64         build_layout;
  u64         build_pool;
  u64[32]     build_sets;
  GpuPipeline build_pipe;
  // Making the first level from the depth image and a visibility buffer
  // together, once `use_visibility` has set it up.
  GpuPipeline vis_pipe;
  // Reading: a set per frame slot with the whole pyramid, for tests.
  u64         read_layout;
  u64[2]      read_sets;
  // What each slot's sets were last written for, so they're rewritten
  // only when the depth image or the pyramid is remade, and only while
  // that slot's frame is being recorded, when nothing uses them.
  u64[2]      slot_depth;
  u64[2]      slot_image;
  u64[2]      slot_read_image;
}
```

### DepthPyramid.width

```fun
pub width() u32
```

### DepthPyramid.height

```fun
pub height() u32
```

### DepthPyramid.levels

```fun
pub levels() u32
```

### DepthPyramid.read_set

```fun
pub read_set() u64
```

The set the current frame slot reads the whole pyramid through, as
laid out by `read_layout`.

### DepthPyramid.prepare

```fun
pub prepare(u32 width, u32 height) str
```

Readies the pyramid for a frame whose depth image is `width` by
`height`: remade when that calls for another size, and this slot's
read set pointed at it. Called before anything this frame binds the
read set. Returns what went wrong, or "".

### DepthPyramid.use_visibility

```fun
pub use_visibility(u64 vis_layout) str
```

Sets up making the first level from a visibility buffer too, bound as
binding 15 of a set laid out by `vis_layout`. Returns what went wrong,
or "".

### DepthPyramid.record_build

```fun
pub record_build(u64 depth_view, u32 width, u32 height, u64 vis_set)
```

Records, in the compute pass being recorded, the building of the
pyramid from depth image `depth_view`, `width` by `height`, which the
pass reads; `prepare` sized it for that earlier in the frame. When
`vis_set` isn't 0, the first level takes each pixel's nearer depth of
the image and the visibility buffer that set binds, the same size.

### DepthPyramid.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

## depth_pyramid_new

```fun
pub fun depth_pyramid_new(VkContext* c) Result<DepthPyramid*, str>
```

Sets up a pyramid on `c`; its image is made at the first build, sized
to the depth image built from.
