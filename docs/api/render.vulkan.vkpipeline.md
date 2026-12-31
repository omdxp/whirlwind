<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.vkpipeline

Vulkan pipelines: graphics pipelines for drawing into the frame, with
SPIR-V shaders from `shaders.fn`, one interleaved vertex buffer, per-draw
values in push constants, and the viewport and scissor set while
drawing; and compute pipelines, one shader each.

## GpuPipeline

```fun
pub compound GpuPipeline {
  u64 pipeline;
  u64 layout;
  // How many bytes of push constants it takes.
  u32 push_size;
  // Graphics or compute, and the shader stages that see the push
  // constants.
  u32 bind_point;
  u32 push_stages;
}
```

A pipeline and the layout its push constants are described by.

### GpuPipeline.bind

```fun
pub bind(VkContext* c)
```

Binds the pipeline for the draws or dispatches that follow in this
frame.

### GpuPipeline.bind_set

```fun
pub bind_set(VkContext* c, u64 set)
```

Binds descriptor set `set` for this pipeline's shaders.

### GpuPipeline.bind_set_at

```fun
pub bind_set_at(VkContext* c, u32 index, u64 set)
```

Binds descriptor set `set` as set number `index`.

### GpuPipeline.push

```fun
pub push(VkContext* c, raw* data)
```

Sets the push constants, `push_size` bytes from `data`.

### GpuPipeline.free

```fun
pub free(VkContext* c)
```

## vertex_attr

```fun
pub fun vertex_attr(u32 location, u32 format, u32 offset) VkVertexInputAttributeDescription
```

One vertex attribute: shader `location`, Vulkan `format` and byte
`offset` within a vertex.

## PipelineDesc

```fun
pub compound PipelineDesc {
  // The shaders, as SPIR-V words; with `mesh`, `vert` is a mesh shader,
  // which makes its own vertices and triangles, and no vertices are read,
  // its workgroup `mesh_threads` wide, as its specialization constant 0.
  flag   mesh;
  u32    mesh_threads;
  u32*   vert;
  num    vert_words;
  u32*   frag;
  num    frag_words;
  // Vertices `stride` bytes apart, laid out by `attrs`; and, when
  // `second_stride` isn't 0, a second buffer's at binding 1, that many
  // bytes apart, for attributes `attrs` places there.
  u32    stride;
  u32    second_stride;
  VkVertexInputAttributeDescription* attrs;
  num    attr_count;
  // Bytes of push constants both stages see.
  u32    push_size;
  // The one descriptor set the shaders read, or 0; or, with `set_count`
  // above zero, the first `set_count` of `set_layouts`, as sets 0 up.
  u64    set_layout;
  u64[4] set_layouts;
  num    set_count;
  // Mixes by source alpha; or, with `additive`, adds onto what's there;
  // or, with `transmit`, adds onto what's there scaled by source alpha, the
  // share of it that gets through, keeping its alpha.
  flag   blend;
  flag   additive;
  flag   transmit;
  // Tests and writes depth in a `VK_FORMAT_D32_SFLOAT` attachment.
  flag   depth;
  // Skips triangles facing away, wound counter-clockwise as front.
  flag   cull_back;
  // Draws depth alone, into no color attachment; `frag` may then be nil.
  flag   depth_only;
  // With `depth`: tests without writing, passing where the depth is
  // equal too, as a sky drawn at the far plane behind everything needs.
  flag   depth_behind;
  // With `depth`: passes where the depth is equal too, and writes it, as
  // shading what was drawn to that depth before needs.
  flag   depth_or_equal;
  // Leaves the color attachment as it is, for a fragment shader that
  // writes its results elsewhere.
  flag   no_color_writes;
  // Pushes each depth written away by this much, and by this much more
  // per unit of slope, as shadow maps need.
  f32    depth_bias;
  f32    depth_slope_bias;
  // The color attachment's format, or 0 for the window's; and those of a
  // second and a third the fragment shader writes as well, 0 for none.
  u32    color_format;
  u32    second_format;
  u32    third_format;
}
```

What a graphics pipeline draws with. Fields left out stay zero: no
vertex input, no push constants, no descriptor set, no blending, no
depth, both faces drawn.

## gpu_pipeline_new

```fun
pub fun gpu_pipeline_new(
  VkContext* c,
  u32*       vert,
  num        vert_words,
  u32*       frag,
  num        frag_words,
  u32        stride,
  VkVertexInputAttributeDescription* attrs,
  num        attr_count,
  u32        push_size,
  u64        set_layout,
  flag       blend
) Result<GpuPipeline, str>
```

Builds a pipeline drawing triangle lists with shaders `vert` and `frag`
(SPIR-V, `vert_words` and `frag_words` words long), vertices `stride`
bytes apart laid out by `attrs`, and `push_size` bytes of push
constants seen by both stages. `set_layout`, when not 0, is the one
descriptor set the shaders read. `blend` mixes by source alpha.

## gpu_pipeline_build

```fun
pub fun gpu_pipeline_build(VkContext* c, PipelineDesc* d) Result<GpuPipeline, str>
```

Builds the graphics pipeline `d` describes.

## gpu_compute_new

```fun
pub fun gpu_compute_new(
  VkContext* c,
  u32*       comp,
  num        words,
  u32        push_size,
  u64*       set_layouts,
  num        set_count
) Result<GpuPipeline, str>
```

Builds a compute pipeline running shader `comp` (SPIR-V, `words` words
long) with `push_size` bytes of push constants and the `set_count`
descriptor set layouts at `set_layouts`, as sets 0 up.
