<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.rendergraph_vk

Runs a `RenderGraph` on Vulkan: allocates the graph's own images at the
frame's size, turns each planned transition into an image or buffer
barrier, and records every pass inside dynamic rendering of the images
it draws into; a pass drawing into none, as a compute pass, records
outside any.

## VkGraphImage

```fun
pub compound VkGraphImage {
  u64        buffer;
  u64        image;
  u64        memory;
  u64        view;
  u32        width;
  u32        height;
  // The memory it takes, in bytes, and the frame it was last asked for.
  u64        taken;
  num        asked;
  GpuTexture texture;
}
```

An image the graph owns, sized to the frame, and the texture the batch
samples it through; or, for a buffer resource, the buffer it names.

## VkRenderGraph

```fun
pub compound VkRenderGraph {
  VkContext*          ctx;
  VkQuads*            quads;
  RenderGraph         graph;
  // One per graph image, by the same index; unused for the backbuffer.
  Vec<VkGraphImage>   targets;
  // One per pass this frame, by the same index.
  Vec<closure() void> records;
  num                 frame;
  // When profiling: each frame slot's timestamps, two a pass, and the
  // names of the passes it timed; and the time each pass has taken, in
  // total, by name.
  flag                profiling;
  u64[2]              timers;
  Vec<str>[2]         timed;
  Vec<PassTime>       times;
  // The time each pass took in the latest frame read back, in order.
  Vec<PassTime>       latest;
}
```

### VkRenderGraph.backbuffer

```fun
pub backbuffer() num
```

The frame being shown, which the context has ready to draw into.

### VkRenderGraph.target

```fun
pub target(str name) Result<num, str>
```

The graph's own image named `name`, the size of the frame and in its
format, made or remade when the frame's size changes.

### VkRenderGraph.color_target

```fun
pub color_target(str name, u32 format) Result<num, str>
```

The graph's own image named `name`, the size of the frame, in
`format`, which later passes can sample.

### VkRenderGraph.storage_target

```fun
pub storage_target(str name, u32 format) Result<num, str>
```

The graph's own image named `name`, the size of the frame, in
`format`, which a compute shader can write and later passes sample.

### VkRenderGraph.color_target_sized

```fun
pub color_target_sized(str name, u32 format, u32 width, u32 height) Result<num, str>
```

The graph's own image named `name`, `width` by `height` whatever the
frame's size, in `format`, which later passes can sample.

### VkRenderGraph.depth_target

```fun
pub depth_target(str name) Result<num, str>
```

The graph's own depth image named `name`, the size of the frame,
made or remade when the frame's size changes.

### VkRenderGraph.depth_target_sized

```fun
pub depth_target_sized(str name, u32 width, u32 height) Result<num, str>
```

The graph's own depth image named `name`, `width` by `height`
whatever the frame's size, which later passes can sample, as a
shadow map.

### VkRenderGraph.buffer

```fun
pub buffer(str name, u64 buffer) num
```

The buffer named `name`, which the caller owns and keeps alive, as a
resource of the graph.

### VkRenderGraph.texture

```fun
pub texture(num i) GpuTexture
```

The texture that samples graph image `i`.

### VkRenderGraph.pass

```fun
pub pass(str name, closure() void record) num
```

Adds a pass for this frame, recorded by `record` when it runs.

### VkRenderGraph.writes

```fun
pub writes(num pass, num image, flag clear, f32 r, f32 g, f32 b, f32 a)
```

### VkRenderGraph.writes_depth

```fun
pub writes_depth(num pass, num image, flag clear)
```

### VkRenderGraph.reads

```fun
pub reads(num pass, num image)
```

### VkRenderGraph.computes

```fun
pub computes(num pass, num buffer)
```

### VkRenderGraph.draws_from

```fun
pub draws_from(num pass, num buffer)
```

### VkRenderGraph.draws_into

```fun
pub draws_into(num pass, num buffer)
```

### VkRenderGraph.compute_reads

```fun
pub compute_reads(num pass, num image)
```

### VkRenderGraph.builds_from

```fun
pub builds_from(num pass, num buffer)
```

### VkRenderGraph.builds

```fun
pub builds(num pass, num buffer)
```

### VkRenderGraph.traces

```fun
pub traces(num pass, num buffer)
```

### VkRenderGraph.vk_image

```fun
pub vk_image(num i) u64
```

The Vulkan image behind graph image `i`.

### VkRenderGraph.vk_view

```fun
pub vk_view(num i) u64
```

### VkRenderGraph.start_profiling

```fun
pub start_profiling() str
```

Times every pass on the GPU from now on, for `profile`.

### VkRenderGraph.latest_times

```fun
pub latest_times() Vec<PassTime>*
```

The time each pass took on the GPU in the latest frame whose timings
are back, a frame or two behind the one being drawn.

### VkRenderGraph.profile

```fun
pub profile() str
```

Each pass's average time on the GPU over the frames profiled, a line
each, slowest first.

### VkRenderGraph.execute

```fun
pub execute()
```

Plans this frame's passes, records the needed ones in order with the
barriers between them, and gets ready for the next frame.

### VkRenderGraph.free

```fun
pub free()
```

## PassTime

```fun
pub compound PassTime {
  str name;
  f64 total_ms;
  num frames;
}
```

The time a pass has taken over the frames profiled; or, in `latest`, in
one frame.

## vk_graph_new

```fun
pub fun vk_graph_new(VkContext* ctx, VkQuads* quads) VkRenderGraph
```
