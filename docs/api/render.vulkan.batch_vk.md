<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.batch_vk

The sprite batcher's Vulkan side. Each frame slot has its own vertex
buffer, written front to back as the frame's draws arrive, so a draw
never overwrites vertices the GPU may still be reading. The draws
themselves are queued and recorded by `replay`, inside whichever render
graph pass draws the scene. Textures are
images in GPU memory, each with the descriptor set that samples it;
a `GpuTexture`'s `id` here is its slot in `textures`, counting from 1.

## VK_FRAME_QUADS

```fun
pub const num VK_FRAME_QUADS = 131072;
```

Quads a frame can draw in all; further ones that frame are dropped.

## VkTexture

```fun
pub compound VkTexture {
  u64  image;
  u64  memory;
  u64  view;
  u64  set;
  // False for an image someone else owns, lent to the batch to sample.
  flag owned;
}
```

A texture uploaded to the GPU, and the descriptor set that samples it.

## QuadOp

```fun
pub compound QuadOp {
  flag    projection;
  f32[16] matrix;
  u32     texture;
  num     first;
  num     quads;
  // Which of the frame's maps in relief it draws instead, or -1.
  num     relief;
}
```

One queued step of the frame's drawing: a new projection, or `quads`
quads from `first` on with `texture`.

## VkQuads

```fun
pub compound VkQuads {
  VkContext*     ctx;
  GpuPipeline    pipe;
  u64            set_layout;
  u64            pool;
  u64            sampler;
  GpuBuffer      indices;
  GpuBuffer[2]   frames;
  // Quads already in this frame's vertex buffer.
  num            used;
  // Quads the last frame had to drop for want of room.
  num            dropped;
  // False while there is no frame to draw into, as while minimized.
  flag           live;
  u32            bound;
  Vec<QuadOp>    ops;
  // The maps in relief this frame draws, and what draws them.
  Vec<ReliefOp>  reliefs;
  GpuPipeline    relief_pipe;
  // Slot `i` holds texture id `i + 1`; a freed slot has an image of 0.
  Vec<VkTexture> textures;
  GpuTexture     white;
  GpuTexture     font;
}
```

### VkQuads.upload

```fun
pub upload(u8* pixels, i32 width, i32 height) GpuTexture
```

Uploads `width` by `height` RGBA pixels, top row first, and returns the
texture, or one with an id of 0 when it couldn't.

### VkQuads.lend

```fun
pub lend(u64 view, i32 width, i32 height) GpuTexture
```

Lends `view`, an image someone else owns, to be sampled as a texture
until `unload` gives its slot back.

### VkQuads.bind_post_texture

```fun
pub bind_post_texture(u64 layout, u32 id)
```

Binds texture `id` for the draws that follow, through pipeline layout
`layout`, which must take the batch's descriptor set layout.

### VkQuads.bind_texture

```fun
pub bind_texture(u32 id)
```

Binds texture `id` for the batch's own draws that follow.

### VkQuads.unload

```fun
pub unload(u32 id)
```

Frees texture `id`, once the GPU is done with every frame using it.

### VkQuads.begin_frame

```fun
pub begin_frame(flag live)
```

Starts collecting the frame `ctx` just began, or drops this frame's
draws when `live` is false.

### VkQuads.replay

```fun
pub replay()
```

Records the frame's queued drawing into the pass being recorded.

### VkQuads.upload_texture

```fun
pub upload_texture(u8* rgba, i32 w, i32 h) GpuTexture
```

### VkQuads.unload_texture

```fun
pub unload_texture(GpuTexture tex)
```

### VkQuads.set_projection

```fun
pub set_projection(Mat4 projection)
```

### VkQuads.draw_quads

```fun
pub draw_quads(f32* verts, num quads, u32 texture)
```

### VkQuads.draw_relief

```fun
pub draw_relief(u32 texture, f32* view)
```

### VkQuads.release

```fun
pub release()
```

## vk_batch_new

```fun
pub fun vk_batch_new(VkContext* ctx, num capacity) Result<SpriteBatch, str>
```

A sprite batch drawing through Vulkan on `ctx`, up to `capacity` quads
per draw call.
