<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.particles_vk

Particles that live on the GPU. Each frame a compute pass moves them,
respawns the ones whose life ran out, and writes a quad for each one on
screen along with the draw's vertex count; the scene then draws them with
one indirect draw, so the CPU never learns how many there are to draw.

## GpuParticles

```fun
pub compound GpuParticles {
  VkContext*  ctx;
  num         count;
  GpuBuffer   state;
  GpuBuffer   quads;
  GpuBuffer   draws;
  u64         set_layout;
  u64         pool;
  u64         set;
  GpuPipeline simulate_pipe;
  GpuPipeline draw_pipe;
  f32         time;
}
```

### GpuParticles.simulate

```fun
pub simulate(VkRenderGraph* g, f32 dt)
```

Adds this frame's compute pass to `g`, moving the particles `dt`
seconds on. It runs only when a later pass draws them.

### GpuParticles.drawn_by

```fun
pub drawn_by(VkRenderGraph* g, num pass)
```

Declares that graph pass `pass` draws the particles.

### GpuParticles.draw

```fun
pub draw()
```

Records the particles' indirect draw into the pass being recorded.

### GpuParticles.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

## gpu_particles_new

```fun
pub fun gpu_particles_new(VkContext* c, num count) Result<GpuParticles*, str>
```

Sets up `count` particles on `c`.
