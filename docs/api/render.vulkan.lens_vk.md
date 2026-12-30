<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.lens_vk

What a camera does with the light it takes in, once the world is drawn:
bloom, the glow bright light spreads into; an exposure that follows how
bright the frame is; and tone mapping into what the window shows.

Bloom is a chain of levels, each half the one before, made from the
frame by `bloom_down.frag` and then, from the smallest up, each added
onto the level above by `bloom_up.frag`, so the largest ends with every
glow, narrow and wide. The exposure is measured from a coarse level of
that chain by `exposure.comp`, and kept between frames, so it adjusts
over a second or so rather than at once.

## BLOOM_LEVELS

```fun
pub const num BLOOM_LEVELS     = 6;
```

Levels in the bloom chain: the first half the frame's size, each after
half the one before.

## EXPOSURE_LEVEL

```fun
pub const num EXPOSURE_LEVEL   = 4;
```

The level the exposure is measured from: small enough to read whole in
one workgroup, large enough that a small bright thing still counts.

## BloomPush

```fun
pub compound BloomPush {
  f32[2] texel;
  f32    first;
  f32    pad;
}
```

The bloom passes' push constants: a pixel of the level read, in its
texture coordinates, and for a step down whether it's the first.

## Flare

```fun
pub compound Flare {
  f32  x;
  f32  y;
  f32  aspect;
  Vec3 light;
  f32  strength;
}
```

The sun as it flares in the lens this frame: where it is on screen, in
texture coordinates, the frame's width over its height, its light, and
how strong the flare is.

### Flare.shows

```fun
pub shows() flag
```

Whether there's anything of it in the frame.

## CameraLens

```fun
pub compound CameraLens {
  f32 exposure;
  f32 tan_x;
  f32 tan_y;
  f32 blur_scale;
  f32 focus;
  f32 blur_most;
  f32 shutter_share;
  // How much water is on it, 0 to 1, and the seconds it's run.
  f32 wet;
  f32 wet_for;
  // How much of the signal it's sent by is lost, 0 to 1, and the seconds.
  f32 lost;
  f32 lost_for;
  // How much of the glow round what's bright it takes, against the usual.
  f32 glow;
}
```

What a physical camera does to the frame, worked out from its settings:
its exposure, or 0 to leave it to the frame's brightness; the tangent of
half the view's width and height, for vignetting, or 0 for none; how far
out of focus is blurred, as the blur's radius in pixels for each unit
of |distance - focus| over distance, the focus distance and the largest
radius; and the share of a frame's motion the shutter is open for.

### CameraLens.blurs

```fun
pub blurs() flag
```

Whether the camera pass has anything to do: depth of field or motion
blur.

## camera_lens_none

```fun
pub fun camera_lens_none() CameraLens
```

No camera of its own: exposure from the frame, no blur or vignetting.

## Lens

```fun
pub compound Lens {
  VkContext*  ctx;
  // Drawing a step down and a step up the chain, each from the one level
  // it reads, bound through `texture_layout`.
  GpuPipeline down_pipe;
  GpuPipeline up_pipe;
  // Measuring and keeping the exposure, and tone mapping, each with a set
  // per frame slot.
  u64         exposure_layout;
  GpuPipeline exposure_pipe;
  u64         tone_layout;
  GpuPipeline tone_pipe;
  // The camera's depth of field and motion blur, a set per frame slot.
  u64         camera_layout;
  GpuPipeline camera_pipe;
  u64[2]      camera_sets;
  // The sun's flare, a set per frame slot laid out as the camera's.
  GpuPipeline flare_pipe;
  u64[2]      flare_sets;
  u64         pool;
  u64[2]      exposure_sets;
  u64[2]      tone_sets;
  u64         sampler;
  // The exposure kept between frames and the luminance last measured.
  GpuBuffer   state;
}
```

### Lens.record_step

```fun
pub record_step(flag down, u32 width, u32 height, flag first)
```

Records, in the pass drawing into the level being made, a step of the
bloom chain with its level read already bound: down from a level
`width` by `height`, `first` when that's the frame itself, or else up
from the smaller level below.

### Lens.record_exposure

```fun
pub record_exposure(u64 level, f32 dt)
```

Records, in the compute pass being recorded, the measuring of the
frame's brightness from bloom level `level` and the exposure moving
toward it, `dt` seconds after the last frame.

### Lens.record_camera

```fun
pub record_camera(
  u64        scene,
  u64        depth,
  CameraLens camera,
  Mat4       reproject,
  f32        near,
  f32        far,
  u32        width,
  u32        height
)
```

Records, in the pass drawing into its own image, the frame `scene`
seen through `camera`: depth of field from `depth`, the camera's near
and far planes `near` and `far`, and motion blur by `reproject`, from
this frame's clip space to the last's, `width` by `height` pixels.

### Lens.record_flare

```fun
pub record_flare(u64 scene, u64 depth, Flare f)
```

Records, in the pass drawing into an image of its own, the flare the
sun leaves in the lens as `f` has it, the frame `scene` and its `depth`
telling how much of the sun is in sight.

### Lens.record_tone

```fun
pub record_tone(u64 scene, u64 bloom, u64 flare, CameraLens camera, Grade look)
```

Records, in the pass drawing into what the window shows, the frame
`scene` with bloom `bloom` mixed in, exposed and tone mapped, through
`camera`'s exposure and vignetting when it has its own, and graded as
`look` says, with the sun's flare from `flare` added, or none for 0.

### Lens.exposure

```fun
pub exposure() f32
```

The exposure applied and the average luminance it was measured from,
as of the last frame the GPU finished.

### Lens.average

```fun
pub average() f32
```

### Lens.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

## lens_new

```fun
pub fun lens_new(VkContext* c, u64 texture_layout) Result<Lens*, str>
```

Sets up the lens on `c`, its bloom passes reading the level they're
made from through descriptor sets laid out by `texture_layout`.
