<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.ocean_vk

The sea: waves simulated on the GPU every frame as `ocean.glsl`
describes, FFTs over a tile that repeats, its results written to two
images with every smaller level made from the one above, then a grid of
vertices round the camera moved by them, which the sea is drawn with and
rays trace.

## OCEAN_WATER

```fun
pub const f32[4] OCEAN_WATER  = [0.012, 0.045, 0.06, 0.07];
```

The light deep water gives back, linear, and its roughness, as
`ocean.frag` shades it, for rays meeting it.

## Ocean

```fun
pub compound Ocean {
  VkContext*  ctx;
  // The simulation's set: the spectrum, two images to write, the same
  // sampled, the grid's vertices and the third image to write; and the set
  // the sea is drawn with, the three images sampled.
  u64         layout;
  u64         draw_layout;
  u64         pool;
  u64         set;
  u64         draw_set;
  GpuPipeline update_pipe;
  GpuPipeline fft_pipe;
  GpuPipeline finish_pipe;
  GpuPipeline grid_pipe;
  GpuPipeline draw_pipe;
  GpuBuffer   spectrum;
  // How far each point moves with the foam in w, the slopes and
  // stretches, and the slopes' squares and product, each with a view of
  // its top level alone for writing.
  GpuImage    waves;
  GpuImage    slopes;
  GpuImage    moments;
  u64         waves_top;
  u64         slopes_top;
  u64         moments_top;
  u64         sampler;
  GpuBuffer   vertices;
  GpuBuffer   indices;
  u32         index_count;
  // This frame's sea: its height, the wind, the time, and the time last
  // frame, for the foam to fade by.
  f32         level;
  f32         wind_x;
  f32         wind_z;
  f32         seconds;
  f32         last_seconds;
  // The whirlpool in it, as `whirl.glsl` has it, and how far round it's
  // turned.
  f32[4]      whirl;
  f32         turned;
}
```

### Ocean.set

```fun
pub set(f32 level, f32 wind_x, f32 wind_z, f32 seconds)
```

This frame's sea: at height `level`, waves raised by `wind` (x and z,
metres a second), `seconds` into their motion.

### Ocean.set_whirl

```fun
pub set_whirl(f32 x, f32 z, f32 radius, f32 strength, f32 turned)
```

The whirlpool in it, its middle at `x` and `z`, `radius` across half of
it, `strength` of all it can be, `turned` radians round.

### Ocean.slopes_view

```fun
pub slopes_view() u64
```

The images with every level, sampled: the slopes, the waves with the
foam in w, and the slopes' moments, for rays meeting the sea to read.

### Ocean.waves_view

```fun
pub waves_view() u64
```

### Ocean.moments_view

```fun
pub moments_view() u64
```

### Ocean.vertex_buffer

```fun
pub vertex_buffer() u64
```

The grid's vertices, for the render graph and the traced scene.

### Ocean.vertex_address

```fun
pub vertex_address() u64
```

What rays trace of the sea: its vertices and triangles.

### Ocean.index_address

```fun
pub index_address() u64
```

### Ocean.vertex_count

```fun
pub vertex_count() u32
```

### Ocean.triangle_count

```fun
pub triangle_count() u32
```

### Ocean.record_simulate

```fun
pub record_simulate(f32 eye_x, f32 eye_z)
```

Records, in the compute pass being recorded, this frame's waves round
a camera at `eye_x`, `eye_z`: the spectrum moved on, its FFTs along
rows then down columns, the images written and their smaller levels
made, then the grid of vertices moved by them.

### Ocean.record_draw

```fun
pub record_draw(u64 frame_set, u64 material_set)
```

Records, in the pass being recorded, the sea drawn through frame set
`frame_set` with material set `material_set`.

### Ocean.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

## whitecap_cover

```fun
pub fun whitecap_cover(f32 speed) f32
```

The share of the sea whitecaps cover in a wind of `speed` metres a
second, by Monahan and O'Muircheartaigh's fit to what's measured at sea
("Optimal Power-Law Description of Oceanic Whitecap Coverage", 1980):
a hundredth at 10 m/s, five at 16. Held to a third.

## normal_quantile

```fun
pub fun normal_quantile(f32 p) f32
```

The value a normally distributed number falls below with chance `p`,
in standard deviations, by Abramowitz and Stegun's rational fit (26.2.23),
good to under a thousandth.

## foam_threshold

```fun
pub fun foam_threshold(f32 speed) f32
```

The stretching below which the surface foams, so whitecaps cover the
share of the sea a wind of `speed` gives: that far below 1 in the
stretching's spread. Nothing foams in a calm.

## ocean_new

```fun
pub fun ocean_new(VkContext* c, u64 frame_layout, u64 material_layout, flag traced) Result<Ocean*, str>
```

Sets up the sea on `c`, drawn after the frame's set (`frame_layout`)
and a material's (`material_layout`), tracing reflections and shadows
when `traced`.
