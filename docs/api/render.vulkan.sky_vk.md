<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.sky_vk

The sky drawn from Earth's atmosphere, with its clouds: the tables
`atmosphere.glsl` describes, kept in storage buffers, and the noise
`clouds.glsl` makes clouds of, in two volumes. What the air lets through,
the light scattered more than once and the noise are worked out once,
when the sky is set up; the sky the camera sees is gathered every frame
by `sky_view.comp`, for the sun where it is and the camera's height,
then its clouds put in front of it and their shadows worked out by
`sky_clouds.comp`, and all of it read by everything that shows the sky
or is lit by it, through the frame's set.

## SKY_VIEW_W

```fun
pub const num SKY_VIEW_W        = 192;
```

## SKY_VIEW_H

```fun
pub const num SKY_VIEW_H        = 108;
```

## Sky

```fun
pub compound Sky {
  VkContext*  ctx;
  // One set for every pass but the noise's: what gets through, light
  // scattered more than once, the sky from the camera with its clouds and
  // their shadows after it, and the noise, sampled.
  u64         layout;
  u64         pool;
  u64         set;
  // The noise pass's own set, writing the two volumes.
  u64         noise_layout;
  u64         noise_set;
  GpuPipeline transmittance_pipe;
  GpuPipeline multi_pipe;
  GpuPipeline view_pipe;
  GpuPipeline clouds_pipe;
  GpuPipeline ambient_pipe;
  GpuPipeline blur_pipe;
  GpuPipeline noise_pipe;
  GpuBuffer   transmittance;
  GpuBuffer   multi;
  GpuBuffer   view;
  GpuImage    shape_noise;
  GpuImage    detail_noise;
  u64         sampler;
  // Whether the noise is made: only once there are clouds, the first
  // frame they're marched.
  flag        noise_made;
}
```

### Sky.view_buffer

```fun
pub view_buffer() u64
```

The sky from the camera, its clouds and their shadows, for the render
graph to order its readers by and for the frame's set to point at.

### Sky.shape_view

```fun
pub shape_view() u64
```

The clouds' noise, and the sampler reading it, for the frame's set.

### Sky.detail_view

```fun
pub detail_view() u64
```

### Sky.noise_sampler

```fun
pub noise_sampler() u64
```

### Sky.record_view

```fun
pub record_view(f32 sun_x, f32 sun_y, f32 sun_z, f32 eye_metres, Vec3 land, f32[4] clouds)
```

Records, in the compute pass being recorded, the sky the camera sees
with the sun toward `sun` and the camera `eye_metres` up; then, with
`clouds` on in w, its clouds in front of it and their shadows, the
weather's coverage in x and the camera's place across the world under
them in y and z, in kilometres; then from it the light of the sky and
of ground the linear colour `land`; then all of it blurred.

### Sky.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

## sky_new

```fun
pub fun sky_new(VkContext* c) Result<Sky*, str>
```

Sets up the sky on `c`, working out the tables and noise that don't
change.
