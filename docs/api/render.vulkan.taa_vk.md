<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.taa_vk

Temporal anti-aliasing on Vulkan: each frame of the 3D world, drawn
from a camera nudged a fraction of a pixel differently every frame, is
blended into a history of the frames before it, so edges and fine
detail come out smooth without drawing more than once. See taa.frag
for how a pixel finds itself in the history.

## TAA_BLEND

```fun
pub const f32 TAA_BLEND = 0.1;
```

How much of each new frame goes into the history: lower is smoother
and slower to follow change.

## Taa

```fun
pub compound Taa {
  VkContext*  ctx;
  GpuPipeline pipe;
  u64         set_layout;
  u64         pool;
  // One set a frame in flight, written each frame while its frame is
  // being recorded, when nothing uses it.
  u64[2]      sets;
  u64         sampler;
}
```

### Taa.record

```fun
pub record(
  u64     current,
  u64     depth,
  u64     history,
  u64     motion,
  Mat4    reproject,
  flag    has_history,
  Vector2 jitter,
  flag    upscaled,
  Vector2 planes
)
```

Records, in the pass drawing into the new history, the blend of this
frame's `current` color with the `history` before it, found through
`motion` where something moved on its own, and elsewhere through
`depth` and `reproject`, this frame's clip space to the last's.
Without `has_history`, the frame is taken as it is. `jitter` is how
far, in clip space, the camera was nudged this frame, and `upscaled`
says the world was drawn smaller than the history it builds.

### Taa.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

## image_binding

```fun
pub fun image_binding(u32 binding) VkDescriptorSetLayoutBinding
```

A picture a full-screen pass's fragment shader reads, at `binding`.

## taa_new

```fun
pub fun taa_new(VkContext* c) Result<Taa*, str>
```

The resolve's pipeline, sets and sampler on `c`.
