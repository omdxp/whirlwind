<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.river_vk

Running water simulated on the GPU: a shallow-water flow over a bed
(`river_flow.comp`), ripples finer than it and rings where drops and
splashes land (`river_ripple.comp`), and spray where the current strikes
what stands in it (`river_spray.comp`); then drawn after everything
solid, so the bed shows through it (`river.frag`), and, from under it,
the world laid over with the water between (`river_under.frag`).
`river.glsl` holds what they share.

## River

```fun
pub compound River {
  VkContext*   ctx;
  // The simulation's set, one a frame slot; and the set the water's drawn
  // with, two a slot: over what's behind it, and over it all from under.
  u64          layout;
  u64          draw_layout;
  u64          pool;
  u64[2]       sets;
  u64[4]       draw_sets;
  GpuPipeline  flow_pipe;
  GpuPipeline  ripple_pipe;
  GpuPipeline  spray_pipe;
  GpuPipeline  behind_pipe;
  GpuPipeline  surface_pipe;
  GpuPipeline  ribbon_pipe;
  GpuPipeline  drops_pipe;
  GpuPipeline  under_pipe;
  GpuBuffer[2] blocks;
  GpuBuffer    bed;
  GpuBuffer    drops;
  // The flow's state twice, what's drawn of it, the tile with every
  // level, and the patch twice.
  GpuImage     state_a;
  GpuImage     state_b;
  GpuImage     show_a;
  GpuImage     show_b;
  GpuImage     tile;
  u64          tile_top;
  GpuImage     patch_a;
  GpuImage     patch_b;
  u64          smooth;
  u64          wrapping;
  RiverBlock   block;
  num          nx;
  num          nz;
  // The patch's corner in its own cells, and whether it's been placed.
  num          patch_x;
  num          patch_z;
  flag         placed;
  num          warm;
  flag         started;
  f32          seconds;
  f32          last_seconds;
  // Seconds it went on for while it warmed and nothing else moved.
  f32          ahead;
  num          splash_count;
  num          hull_count;
  num          emitter_count;
}
```

### River.drawn_over

```fun
pub drawn_over(u64 world, u64 depth, u64 behind, u64 behind_again)
```

The frame's images the water's drawn over: the world and its depth,
and the copy of it kept to show through; the same again for the pass
laid over it all from under the water.

### River.set

```fun
pub set(f32 seconds, f32 rain)
```

Moves the river on to `seconds`, rain falling on it as hard as `rain`,
0 to 1.

### River.splash

```fun
pub splash(Vec3 at, f32 radius, f32 push)
```

Pushes the water down at `at`, over `radius` metres, by `push` metres:
what falls in, or a hull rocking.

### River.hull

```fun
pub hull(Mat4 world, f32 length, f32* widths)
```

Keeps the water out of a hull afloat this frame: `world` places it, its
bow along x, `length` metres long at the water and half as wide there
as the `HULL_WIDTHS` of `widths`, evenly spaced from stern to bow.

### River.drops_buffer

```fun
pub drops_buffer() u64
```

### River.laps

```fun
pub laps(Vec3 eye) flag
```

Whether `eye` is under the water, or so near it its waves reach a lens
there, where it's simulated.

### River.over

```fun
pub over(Vec3 eye) flag
```

Whether `eye` is under the water, where it's simulated.

### River.record_simulate

```fun
pub record_simulate(Vec3 eye, Vec3 ahead)
```

Records, in the compute pass being recorded, the water moved on to
this frame, seen by a camera at `eye` looking along `ahead`.

### River.record_behind

```fun
pub record_behind(u64 frame_set)
```

Records, in the pass being recorded, the copy of the world so far the
water shows through.

### River.record_draw

```fun
pub record_draw(
  u64 frame_set,
  u64 material_set,
  u64 vertices,
  u64 offset,
  u64 indices,
  u32 count
)
```

Records, in the pass being recorded, the water: where it's simulated,
the ribbon past that (`count` indices, none when 0), and the spray.

### River.record_under

```fun
pub record_under(u64 frame_set)
```

Records, in the pass being recorded, the world laid over with the
water between it and a camera under the surface.

### River.free

```fun
pub free()
```

## river_new

```fun
pub fun river_new(
  VkContext* c,
  RiverBed*  bed,
  u64        frame_layout,
  u64        material_layout,
  flag       traced
) Result<River*, str>
```

The river running over `bed`, drawn after the frame's set
(`frame_layout`) and a material's (`material_layout`), tracing
reflections when `traced`.
