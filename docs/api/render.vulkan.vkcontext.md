<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.vkcontext

A Vulkan 1.3 device drawing into a window: the instance, the window's
surface, one graphics queue, the swapchain, and the per-frame command
buffers and synchronization. Frames render with dynamic rendering, so
there are no render pass or framebuffer objects.

## FRAMES_IN_FLIGHT

```fun
pub const num FRAMES_IN_FLIGHT = 2;
```

Frames the CPU records ahead of the GPU.

## HDR_FORMAT

```fun
pub const u32 HDR_FORMAT       = VK_FORMAT_R16G16B16A16_SFLOAT;
```

What the 3D world is drawn into: linear light, brighter than white
allowed, tone mapped for the window once the frame is whole.

## HeldKind

```fun
pub enum HeldKind {
  Images = 0,
  Meshes = 1,
  Rays   = 2,
  Data   = 3,
  Shared = 4,
}
```

What GPU memory is held for.

## GpuHeld

```fun
pub compound GpuHeld {
  num[5] bytes;
  num    all;
}
```

## VkContext

```fun
pub compound VkContext {
  Vk                            vk;
  // Pipelines built before, kept from run to run in `PIPELINE_CACHE`
  // beside the executable, so a run builds them without compiling their
  // shaders again; 0 without one.
  u64                           pipeline_cache;
  raw*                          instance;
  u64                           surface;
  raw*                          physical;
  raw*                          device;
  raw*                          queue;
  u32                           queue_family;
  // The GPU's name and the Vulkan version its driver offers, and the
  // nanoseconds one count of its timestamps is.
  str                           device_name;
  GpuKind                       kind;
  u32                           api_version;
  f32                           timestamp_ns;
  // When the GPU began and ended each frame slot's work, 0 where it can't
  // say, whether a slot has been timed, and the seconds the latest took.
  u64                           stamps;
  flag[FRAMES_IN_FLIGHT]        stamped;
  f32                           gpu_seconds;
  // The most bytes one storage buffer binding may span.
  num                           storage_range;
  // What the GPU offers beyond the baseline, and so which paths it takes.
  GpuCaps                       caps;
  // Whether the driver says how much memory's being used.
  flag                          tells_memory;
  // How many invocations the GPU prefers a mesh shader's workgroup to
  // have, 0 when it doesn't say.
  u32                           mesh_preferred_threads;
  VkPhysicalDeviceMemoryProperties memory;
  raw*                          window;
  flag                          vsync;
  // Whether the swapchain was made to be shown some other way.
  flag                          stale;
  u64                           swapchain;
  u32                           format;
  VkExtent2D                    extent;
  u32                           image_count;
  u64[8]                        images;
  u64[8]                        views;
  // Signaled when an image's rendering is done; one per image, since an
  // image can't be presented twice before it comes back.
  u64[8]                        render_done;
  // Given each frame's pixels as it's finished, while set: four bytes
  // each, `width` by `height`, blue first when `bgra`, top row first.
  fun(u8*, num, num, flag) void taker;
  // Where they are copied back to, kept from frame to frame.
  GpuBuffer                     taken;
  // What it holds now and the most it has held, kind by kind, in bytes.
  GpuHeld                       held;
  GpuHeld                       most;
  // Whether frames can be copied back for screenshots.
  flag                          readable;
  u64                           pool;
  raw*[2]                       cmds;
  // What's recorded to in their place, or nil (see `record_to`).
  raw*                          aside;
  u64[2]                        image_ready;
  // Counts the GPU's finished submits: every submit signals the next
  // value, so a value reached means everything up to that submit is done.
  u64                           timeline;
  u64                           submitted;
  // The value each frame slot's last submit signals.
  u64[2]                        slot_done;
  // Frees waiting for the GPU to finish the work that used them.
  Vec<Retired>                  retired;
  num                           frame;
  u32                           image_index;
  flag                          frame_open;
}
```

### VkContext.barrier

```fun
pub barrier(
  raw* cmd,
  u64  image,
  u32  old_layout,
  u32  new_layout,
  u32  src_access,
  u32  dst_access,
  u32  src_stage,
  u32  dst_stage
)
```

Records a layout change for color image `image`.

### VkContext.image_barrier

```fun
pub image_barrier(
  raw*                    cmd,
  u64                     image,
  VkImageSubresourceRange range,
  u32                     old_layout,
  u32                     new_layout,
  u32                     src_access,
  u32                     dst_access,
  u32                     src_stage,
  u32                     dst_stage
)
```

Records a layout change for the part `range` of `image`.

### VkContext.slot

```fun
pub slot() num
```

Which of the `FRAMES_IN_FLIGHT` frame slots is being recorded; what
a slot's frame uses is free again once it comes round to it.

### VkContext.run_once_begin

```fun
pub run_once_begin() raw*
```

Starts recording commands to run once, outside any frame, as for an
upload. `run_once_end` submits them and waits.

### VkContext.run_once_end

```fun
pub run_once_end(raw* cmd)
```

### VkContext.completed

```fun
pub completed() u64
```

The timeline value the GPU has reached.

### VkContext.wait

```fun
pub wait(u64 value)
```

Waits until the GPU has finished every submit up to `value`.

### VkContext.later

```fun
pub later(closure() void free)
```

Runs `free` once the GPU is done with all work recorded so far,
including the frame being recorded, without waiting for it now.

### VkContext.drain

```fun
pub drain()
```

Waits for all submitted work and runs every pending free, as before
releasing what those frees use.

### VkContext.cmd

```fun
pub cmd() raw*
```

The command buffer of the frame being recorded.

### VkContext.record_to

```fun
pub record_to(raw* cmd)
```

Has what's recorded go to `cmd`, one from `run_once_begin`, rather than
the frame's, until called with nil.

### VkContext.wait_for_screen

```fun
pub wait_for_screen(flag on)
```

Whether frames wait for the screen, from the next on.

### VkContext.gpu_memory

```fun
pub gpu_memory() MemoryUse
```

What the GPU's memory is given to just now: this program's share, and
what the driver keeps from it for everything else.

### VkContext.gpu

```fun
pub gpu() Gpu
```

The GPU's name, sort and memory.

### VkContext.begin_frame

```fun
pub begin_frame() flag
```

### VkContext.begin_pass

```fun
pub begin_pass(f32 r, f32 g, f32 b, f32 a)
```

Starts drawing into the frame's image, cleared to `r`, `g`, `b`, `a`.

### VkContext.set_viewport

```fun
pub set_viewport()
```

Draws to the whole frame. Flipped, so clip space points up as it does
in OpenGL and the same matrices draw the same picture on either
backend.

### VkContext.set_viewport_area

```fun
pub set_viewport_area(u32 x, u32 y, u32 width, u32 height)
```

Draws into the `width` by `height` region at `x`, `y` of what is
being drawn into, flipped as everywhere else so +y in clip space is up.

### VkContext.end_pass

```fun
pub end_pass()
```

### VkContext.end_frame

```fun
pub end_frame(str shot) flag
```

Finishes the frame and shows it. With `shot` set, the frame is also
copied back and written there as a PNG; returns false if that failed.

### VkContext.rebuild

```fun
pub rebuild() flag
```

Recreates the swapchain after the window changed size. Returns false
while the window has no area.

### VkContext.memory_type

```fun
pub memory_type(u32 bits, u32 wanted) num
```

The index of a memory type allowed by `bits` with every flag in
`wanted`, or -1.

### VkContext.memory_held

```fun
pub memory_held() str
```

How much GPU memory it holds and the most it has, a line a kind, in
megabytes.

### VkContext.host_buffer

```fun
pub host_buffer(u64 size, u32 usage) Result<GpuBuffer, str>
```

A buffer the CPU writes or reads directly, through `mapped`.

### VkContext.readback_buffer

```fun
pub readback_buffer(u64 size, u32 usage) Result<GpuBuffer, str>
```

A buffer the GPU writes and the CPU reads back, through `mapped`: in
memory the CPU caches where there's any, reading uncached memory word
by word being many times slower.

### VkContext.storage_fits

```fun
pub storage_fits(num count, num stride) num
```

How many of `count` items, `stride` bytes each, one storage buffer
binding can hold on this device: all of them, or as many as fit.

### VkContext.device_buffer

```fun
pub device_buffer(u64 size, u32 usage) Result<GpuBuffer, str>
```

A buffer only the GPU reads and writes, in its own memory.

### VkContext.draws_meshes

```fun
pub draws_meshes() flag
```

Whether the device was made with mesh shaders, so clusters are drawn by
them.

### VkContext.vertex_stages

```fun
pub vertex_stages() u32
```

The stages that place vertices, which descriptor sets read while
placing them must name: vertex shaders, and mesh shaders on a device
drawing with them.

### VkContext.traces

```fun
pub traces() flag
```

Whether the device was made with ray queries, so acceleration
structures can be built and traced.

### VkContext.build_input_usage

```fun
pub build_input_usage(u32 usage) u32
```

The usage a buffer needs, on top of `usage`, to be read by a build of
an acceleration structure: none on a device that doesn't trace.

### VkContext.address

```fun
pub address(GpuBuffer* b) u64
```

Where `b` is on the device, for a buffer made with
`VK_BUFFER_USAGE_SHADER_DEVICE_ADDRESS_BIT`.

### VkContext.create_image

```fun
pub create_image(
  u32 width,
  u32 height,
  u32 format,
  u32 levels,
  u32 usage,
  u32 aspect
) Result<GpuImage, str>
```

An image in GPU memory, `width` by `height` in `format` with `levels`
mip levels, for `usage`, with a view of all its levels as `aspect`
(color or depth); its contents start undefined.

### VkContext.create_volume

```fun
pub create_volume(u32 width, u32 height, u32 depth, u32 format, u32 usage) Result<GpuImage, str>
```

A three-dimensional image, `width` by `height` by `depth`, in
`format`, with a view of it.

### VkContext.create_layers

```fun
pub create_layers(
  u32 width,
  u32 height,
  u32 layers,
  u32 format,
  u32 levels,
  u32 usage
) Result<GpuImage, str>
```

An array of `layers` images, each `width` by `height` in `format`
with `levels` mip levels, for `usage`, with a view of every layer and
level as an array; its contents start undefined.

### VkContext.upload_image

```fun
pub upload_image(u8* rgba, num width, num height, u32 format, flag mips) Result<GpuImage, str>
```

A `width` by `height` image in GPU memory holding the RGBA pixels at
`rgba`, in `format`, sampled by shaders. With `mips`, every smaller
level down to one pixel is made from the one above by linear blits.

### VkContext.upload_levels

```fun
pub upload_levels(Vec<u8> chain, num width, num height, u32 format) Result<GpuImage, str>
```

A `width` by `height` image like `upload_image`'s, with every level
given: `chain` holds them one after another, each half the one above.

### VkContext.copy_levels

```fun
pub copy_levels(
  raw*      cmd,
  GpuImage* from,
  u32       skip,
  GpuImage* to,
  u32       first  = 0,
  u32       at     = 0,
  u32       layers = 1
)
```

Copies `layers` layers of `from`, from layer `first` on, every level of
them below its first `skip`, into the levels of `to` from layer `at`
on, which are that size, recorded into `cmd`: `from` as shaders read
it, before and after, and `to`, whatever it held, after.

### VkContext.free_image

```fun
pub free_image(GpuImage* g)
```

Destroys `g` now; the caller makes sure no frame still reads it.

### VkContext.upload_buffer

```fun
pub upload_buffer(raw* data, u64 size, u32 usage) Result<GpuBuffer, str>
```

A buffer in GPU memory holding a copy of `size` bytes at `data`, for
`usage`; the copy goes through a staging buffer, and is done when
this returns.

### VkContext.copy_into

```fun
pub copy_into(GpuBuffer* dst, GpuBuffer* from, u64 size)
```

Copies the first `size` bytes of `from` into `dst`, after whatever
used either before and before whatever does after.

### VkContext.upload_into

```fun
pub upload_into(GpuBuffer* dst, u64 offset, raw* data, u64 size) str
```

Copies `size` bytes at `data` into `dst` from byte `offset` on, through
a staging buffer. While a frame is being recorded the copy goes into
that frame, ahead of its drawing, so nothing waits for the GPU;
otherwise it is done when this returns. `dst` must allow transfers
into it. Returns why it failed, or "".

### VkContext.memory_barrier

```fun
pub memory_barrier(raw* cmd, u32 src_access, u32 dst_access, u32 src_stage, u32 dst_stage)
```

Records a barrier making `buffer`'s earlier accesses visible to later
ones.
Orders all memory accesses `src_access` at `src_stage` before those
`dst_access` at `dst_stage`, in whatever buffers.

### VkContext.buffer_barrier

```fun
pub buffer_barrier(
  raw* cmd,
  u64  buffer,
  u32  src_access,
  u32  dst_access,
  u32  src_stage,
  u32  dst_stage
)
```

### VkContext.free_buffer

```fun
pub free_buffer(GpuBuffer* b)
```

### VkContext.readback_begin

```fun
pub readback_begin(raw* cmd, u64 image) Readback
```

Records a copy of `image`, moved to a transfer layout, into the
buffer frames are read back through, made again when it's too small.

### VkContext.readback_finish

```fun
pub readback_finish(Readback* rb, str path) flag
```

Writes a finished readback to `path` as a PNG.

### VkContext.close

```fun
pub close()
```

Waits for the GPU and destroys everything, the instance last.

## Retired

```fun
pub compound Retired {
  // The timeline value after which it runs; 0 while that is the frame
  // being recorded, not yet submitted.
  u64            after;
  closure() void run;
}
```

A free to run once the timeline reaches `after`.

## color_range

```fun
pub fun color_range() VkImageSubresourceRange
```

The whole of a single-layer color image.

## depth_range

```fun
pub fun depth_range() VkImageSubresourceRange
```

## vk_context_open

```fun
pub fun vk_context_open(VkContext* c, raw* window, flag vsync) Result<flag, str>
```

Sets up Vulkan on `window`, a GLFW window opened without an OpenGL
context, with the loader already in `c.vk`.

## GpuImage

```fun
pub compound GpuImage {
  u64  image;
  u64  memory;
  u64  view;
  u32  width;
  u32  height;
  u32  levels;
  u64  taken;
  flag packed;
}
```

An image in GPU memory, the view shaders sample it through, its size,
how many mip levels it has, and whether it's packed into blocks.

## GpuBuffer

```fun
pub compound GpuBuffer {
  u64      buffer;
  u64      memory;
  raw*     mapped;
  u64      size;
  // What it's counted as holding, and how much with its alignment.
  HeldKind held;
  u64      taken;
}
```

A Vulkan buffer and its memory, mapped at `mapped` when the CPU can
reach it, or nil.

## Readback

```fun
pub compound Readback {
  GpuBuffer buf;
  u32       width;
  u32       height;
}
```

A frame being copied back from the GPU for a screenshot.
