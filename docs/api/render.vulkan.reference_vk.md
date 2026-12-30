<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.reference_vk

The world path traced, as a reference for the raster paths to be checked
against: `pathtrace.comp` adds one path a pixel each frame to the light
gathered so far, and `reference.frag` draws the average into the world's
image. What was gathered is kept while the scene and camera hold still,
and dropped the moment anything changes.

## MOST_PATHS

```fun
pub const num MOST_PATHS   = 65536;
```

Paths a pixel gathers before tracing stops, the picture as good as it
gets for a still scene.

## MAX_TRACED_TEXTURES

```fun
pub const num MAX_TRACED_TEXTURES = 1024;
```

Textures path tracing reads at most, `MATERIAL_TEXTURES` a material, as
`pathtrace.comp` has them.

## TracedTextures

```fun
pub compound TracedTextures {
  u64* views;
  u32* layouts;
  num  count;
  u64  sampler;
  num  version;
}
```

Every material's textures as path tracing reads them: `count` image
views, each in its layout, all read through `sampler`, and how many
times they changed.

## write_traced_textures

```fun
pub fun write_traced_textures(VkContext* c, u64 set, u32 binding, TracedTextures textures)
```

Points binding `binding` of descriptor set `set`, an array of
`MAX_TRACED_TEXTURES` combined image samplers, at `textures`, every slot
past them at the first. The set mustn't be in use by a frame still on
the GPU.

## Reference

```fun
pub compound Reference {
  VkContext*  ctx;
  // A set a frame slot pointing at the gathered light, for the tracer and
  // the pass drawing it, and at every material's textures, for the
  // tracer; and what each slot's set was last pointed at.
  u64         layout;
  u64         pool;
  u64[2]      sets;
  u64[2]      set_buffers;
  num[2]      set_versions;
  GpuPipeline trace_pipe;
  GpuPipeline draw_pipe;
  GpuBuffer   gathered;
  u32         width;
  u32         height;
  // Paths gathered a pixel since the scene last changed.
  num         paths;
}
```

### Reference.buffer

```fun
pub buffer(u32 width, u32 height) u64
```

The gathered light, `width` by `height`, for the render graph to order
the passes by; 0 when there's no memory for it.

### Reference.record_trace

```fun
pub record_trace(u64 frame_set, flag changed, TracedTextures textures, f32 aperture, f32 focus)
```

Records, in the compute pass being recorded, one more path a pixel
through frame set `frame_set`, materials reading `textures`, through a
thin lens `aperture` metres across in radius focused `focus` metres
away (a pinhole when the aperture is 0), starting
again when the scene or camera `changed` since last frame. Nothing once
every pixel has gathered `MOST_PATHS`.

### Reference.record_draw

```fun
pub record_draw(u64 frame_set)
```

Records, in the pass being recorded, the average of what each pixel
gathered, drawn over the whole image.

### Reference.gathered_paths

```fun
pub gathered_paths() num
```

Paths each pixel has gathered since the scene last changed.

### Reference.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

## reference_new

```fun
pub fun reference_new(VkContext* c, u64 frame_layout, u32 color_format) Result<Reference*, str>
```

Sets up path tracing on `c`, its passes reading the frame's set through
`frame_layout` and drawing into an image of format `color_format`.
