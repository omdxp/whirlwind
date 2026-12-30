<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.fog_vk

Fog drawn through a volume: a grid of froxels along the camera's
frustum, lit and gathered front to back by `fog.comp` with the sun
reaching each where a ray to it, or its shadow maps, say it does, so
light coming through a gap shows as shafts, then laid over the world by
`fog.frag` at each pixel's depth. Both read the frame's set, for the camera, the sun, the sky and
the probes; the froxels sit in a storage buffer the render graph orders
between them.

## FOG_X

```fun
pub const num FOG_X        = 160;
```

The grid: froxels across, down and deep. Across and down follow a 16:9
frame at a froxel every 8 pixels of 1280x720.

## FOG_Y

```fun
pub const num FOG_Y        = 90;
```

## FOG_Z

```fun
pub const num FOG_Z        = 64;
```

## FOG_FORWARD

```fun
pub const f32 FOG_FORWARD  = 0.2;
```

How much the fog scatters light forward rather than back, -1 to 1:
toward the sun it glows.

## FogVolume

```fun
pub compound FogVolume {
  VkContext*  ctx;
  // Set 1 of both passes: the froxels and, for laying them over the
  // world, its depth, one set per frame slot.
  u64         layout;
  u64         pool;
  u64[2]      sets;
  GpuPipeline light_pipe;
  GpuPipeline apply_pipe;
  GpuBuffer   froxels;
  u64         sampler;
}
```

### FogVolume.buffer

```fun
pub buffer() u64
```

The froxels, for the render graph to order the passes by.

### FogVolume.prepare

```fun
pub prepare(u64 depth)
```

Points this frame slot's set at the froxels and the world's depth in
image view `depth`, before either pass is recorded.

### FogVolume.record_light

```fun
pub record_light(u64 frame_set, f32 far)
```

Records, in the compute pass being recorded, the lighting and
gathering of the volume, with the frame's set `frame_set` and a view
reaching `far` metres.

### FogVolume.record_apply

```fun
pub record_apply(u64 frame_set, f32 far)
```

Records, in the pass drawing into the world, the volume laid over it
at the depths `prepare` named, with the same frame set and view.

### FogVolume.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

## fog_volume_new

```fun
pub fun fog_volume_new(VkContext* c, u64 frame_layout) Result<FogVolume*, str>
```

Sets up the fog volume on `c`, its passes reading the frame's set laid
out by `frame_layout` as set 0.
