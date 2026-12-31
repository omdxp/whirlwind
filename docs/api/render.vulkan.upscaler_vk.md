<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.upscaler_vk

The port a library that builds the whole picture up from a world drawn
smaller plugs into on Vulkan, and what's drawn round it: the colour,
movement and masks it's given, and its picture kept as anti-aliasing
keeps its own. The engine's own upscaling, in `taa_vk`, needs none of
this and stands in wherever a library can't.

## MOVED_FORMAT

```fun
pub const u32 MOVED_FORMAT    = VK_FORMAT_R16G16_SFLOAT;
```

The formats of how far each pixel moved and of how much what's there
changes without moving.

## CHANGING_FORMAT

```fun
pub const u32 CHANGING_FORMAT = VK_FORMAT_R8_UNORM;
```

## UpscaleFrame

```fun
pub compound UpscaleFrame {
  u64     color;
  u64     depth;
  // How far each pixel was last frame, from where it is, in shares of the
  // picture's width and height.
  u64     moved;
  // How much of each pixel changes without moving, 0 to 1.
  u64     changing;
  u64     out;
  // The size the world was drawn at, and the size to build it up to.
  u32     drawn_width;
  u32     drawn_height;
  u32     width;
  u32     height;
  // How far the camera was nudged, in pixels of what was drawn, down the
  // screen for a `y` above 0.
  Vector2 nudge;
  // The time since the last frame, and whether what came before it is of
  // something else, and no use.
  f32     seconds;
  flag    afresh;
  // The camera's near and far planes, metres, and its vertical field of
  // view, in radians.
  f32     near;
  f32     far;
  f32     fov;
  // How much crisper than built it's made, 0 to 1.
  f32     crisper;
}
```

One frame for an upscaler: its images, each ready for a compute shader
to read, and `out` for one to write, and how they were drawn.

## Upscaler

```fun
pub shape Upscaler {
  // Gets ready to build pictures `width` by `height`, from a world drawn
  // up to that size; false when it can't.
  ready(u32 width, u32 height) flag;
  // Records into the frame's commands the building of `f`.
  record(UpscaleFrame* f);
  free();
}
```

## nudge_steps

```fun
pub fun nudge_steps(u32 drawn, u32 shown) num
```

How many frames the camera's nudges go before they repeat, for a world
`drawn` pixels wide shown `shown` wide: enough that every pixel shown is
drawn about eight times.

## UpscalePasses

```fun
pub compound UpscalePasses {
  VkContext*  ctx;
  GpuPipeline from;
  GpuPipeline kept;
  GpuPipeline deep;
  u64         set_layout;
  u64         pool;
  // One for each pass, for each frame in flight.
  u64[DRAWN_FOR* FRAMES_IN_FLIGHT] sets;
  u64         sampler;
}
```

### UpscalePasses.record_from

```fun
pub record_from(u64 current, u64 depth, u64 motion, Mat4 reproject, Vector2 jitter)
```

Records, in the pass drawing into the colour, the movement and the
mask an upscaler's given, the making of them from the world drawn, its
`current` colour, `depth` and `motion`. `reproject` and `jitter` are as
`Taa.record` has them.

### UpscalePasses.record_kept

```fun
pub record_kept(u64 built, u64 depth, Vector2 jitter)
```

Records, in the pass drawing into the new history, the picture `built`
with the depth of the world it was built from.

### UpscalePasses.record_copy

```fun
pub record_copy(u64 built, u64 depth, Vector2 jitter)
```

Records, in the pass drawing into it, a copy of the picture `built`, for
what isn't to be kept to be drawn over.

### UpscalePasses.record_depth

```fun
pub record_depth(u64 depth, Vector2 jitter)
```

Records, in the pass drawing into a depth image the window's size, the
`depth` of the world drawn smaller.

### UpscalePasses.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

## upscale_passes_new

```fun
pub fun upscale_passes_new(VkContext* c) Result<UpscalePasses*, str>
```
