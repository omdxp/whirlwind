# Rendering

Whirlwind draws through its own renderer. 2D scenes draw through `Gfx`
on OpenGL 3.3 or Vulkan 1.3; the 3D world is drawn through `Scene3D` on
Vulkan, through MoltenVK on macOS.

## Drawing a 3D world

A scene uploads meshes and models once and draws them by handle each
frame:

```fun
MeshId cube = r.upload_mesh(&box_mesh).unwrap();
ModelId lantern = r.upload_model(&model).unwrap();

r.look(cam.view(), 0.9, aspect, 0.1, 500, cam.position);
r.light(sun_dir, vec3(3.6, 3.6, 3.6));
r.draw(cube, mat4_translation(vec3(0, 1, 0)), vec3(0.8, 0.3, 0.2));
r.draw_model(lantern, placed);
```

- `upload_models` uploads many at once, their images read many models' at a
  time, a good deal quicker than one by one. `ui/loading` shows a line
  drawing itself, or a bar, while that goes on, and keeps the window
  answering.
- `draw` and `draw_surface` draw a mesh in one colour, matte or with a
  metalness and roughness; `draw_glow` draws one glowing; `draw_model`
  draws every part of a model with its materials; `draw_skinned` poses a
  skinned model by its joints and blends a shaped one toward its shapes;
  `draw_material` draws any mesh with one of a model's materials.
- `point_light` adds a point light for the frame.
- Copies of a mesh are drawn together in one instanced draw, each reading
  where it is and its material from an instance buffer, after what the
  camera and each shadow cascade can't see is culled.

Materials are glTF's metallic-roughness: base colour, metal and
roughness, normal and emissive textures, mipmapped, with GGX specular and
height-correlated Smith shadowing. A material's look can also be cloth,
with sheen; skin, its light bleeding through the surface; hair, shaded as
strands; or an eye, its iris seen through the cornea.

## GPU paths

Some features take a faster path where the GPU offers what it needs, and
every GPU runs the baseline path. `ww caps` says what the GPU offers and
which path each feature takes, and every Vulkan scene prints it in one
line as it starts.

| Path | Fast where the GPU has | Fast path | Fallback |
|---|---|---|---|
| `ray-query` | Ray queries | Shadows, reflections and light probes traced through acceleration structures; the path-traced reference | Cascaded shadow maps, screen-space reflections and reflection probes, light probes captured as cube faces |
| `mesh-shaders` | Mesh shaders | Each picked cluster of virtual geometry drawn whole by one workgroup | Picked clusters expanded into one index list, drawn indexed |
| `visibility-buffer` | 64-bit atomics | Virtual geometry drawn into a visibility buffer and shaded once a pixel | Drawn and shaded as it rasterizes |
| `compute-raster` | 64-bit atomics | Clusters a few pixels across rasterized by a compute shader | The hardware rasterizer |
| `packed-textures` | BC7 images | Models' images packed into blocks as they load, a quarter the memory | Images kept as they are |
| `draw-count` | Draw-indirect count | Set aside: no faster on the GPUs measured | One indirect draw |

Any command takes `-paths` to force paths, to compare them:
`-paths ray-query=fallback,mesh-shaders=fallback`. A fast path the GPU
can't take is refused with the reason. CI draws its scenes on the fast
paths and again with every fallback, and checks the frames agree.

## Light

- **The sun's shadows**: traced where rays are, one ray a pixel toward a
  point on the sun's disc that moves every frame, which anti-aliasing
  turns into penumbrae sharp at contact and widening with distance.
  Elsewhere, three cascaded shadow maps, texel-snapped and filtered,
  cached between frames for virtual geometry. `shadow_distance` limits how
  far they reach, so they stay sharp under a long view.
- **Light from all round**: `global_illumination(spacing)` lights the world
  with what it bounces about, gathered by light probes round the camera
  and kept as spherical harmonics. Where rays are traced, probes gather
  light along 256 rays each, a ray meeting a surface seeing it lit by the
  sun and by the probes' last bounce, so light bounces on and on, and
  each pixel sends a ray of its own, more where something moving shades it.
  Elsewhere probes are captured as six small cube faces, a few a frame.
- **Reflections**: traced where rays are, one ray a pixel drawn from the
  surface's roughness, blended over frames into the blur it gives. Dull
  surfaces, as a dry road or a wall, take the probes' light instead: what
  they reflect is too blurred and too faint to be worth a ray.
  Elsewhere, screen-space reflections from last frame's picture, and
  reflection probes, `reflection_box`, for what's off screen.
- **Point lights**: a compute pass lists the lights reaching each cluster
  of the view, and shading reads only its own cluster's list.

## Sky and weather

- `stars(shown)`: the stars in that sky, `light` being the moon's by night.
- `atmosphere(on, land)`: the sky from Earth's air, haze and ozone, worked
  into tables after Hillaire's method, blue by day and reddening round a
  low sun, the sun's light at the ground what the air lets through.
- `clouds(coverage, drift)`: a layer of clouds shaped from Perlin-Worley
  noise, lit through themselves, shading the ground and dimming the sky.
- `rain(falling, wet, seconds)`: streaks round the camera, and surfaces
  wetted after Lagarde: porous ones darken, everything takes a film of
  water, puddles gather where the ground dips.
- `draw_ocean(level, wind, seconds)`: open sea, waves simulated on the
  GPU every frame after Tessendorf, foaming where they break.
- `draw_water(mesh, world, width, speed, seconds)`: a river along a ribbon
  `river_mesh` lays, rippling downstream with foam along its banks.
- `river(&bed)`, then `draw_river(beyond, seconds)` a frame: a river that's
  simulated. A `RiverBed` (river.fn) is the ground under it on a grid, with
  whatever stands in the water raised out of it: piers (`stand_by`), stones
  (`stone`), and the way it runs (`run_along`). The current heaps up before
  them, parts, eddies and foams behind, throws spray where the bed says it
  does (`sprays`), carries ripples along, takes rain's rings and whatever
  `splash` drops in, and is clear where it's shallow. With the camera under
  its surface, the world is seen through the water: light in shafts and
  moving lines, bubbles, and the sky in a round window overhead. `beyond` is
  the ribbon drawn past the simulated stretch.
- `Shoal` (shoal.fn): fish holding their places against the current, bent as
  they swim.
- `fog(density, falloff)`: height fog coloured by the sky; with the sun,
  it's lit through a grid of froxels, so light through a gap shows as
  shafts.

## The camera

The world is drawn in linear light into an HDR image, then:

- **Anti-aliasing**, on by default: the camera nudged a fraction of a pixel
  each frame, each frame blended into the ones before it, found again
  through depth and motion vectors.
- **Upscaling**: `render_scale(s)` draws the world at that share of the
  window's size, anti-aliasing building the full picture back up. On
  Windows, `upscaling(.Fsr, sharpness)` has AMD FidelityFX Super
  Resolution 3.1 do that instead, on any maker's GPU, once
  `scripts/fetch-fsr.sh` has put it in `vendor/fsr`; it says whether it
  can, the engine's own standing in where it can't. Rain and snow are
  drawn over the full picture either way.
- **Bloom and exposure**: a six-level bloom chain, and an exposure that
  follows how bright the frame is.
- **A physical camera**: `physical_camera(f_number, shutter, iso, focus)`
  exposes as a camera does, blurs what's out of focus by the lens's circle
  of confusion, smears what moves while the shutter is open, and darkens
  the corners.

## The path-traced reference

Where rays are traced, `path_trace(true)` path traces the world rather
than drawing it: one path a pixel each frame, gathered while nothing
changes, bouncing with the same materials and textures, the sun and point
lights sampled at every bounce, fog scattering light between surfaces,
light walking under skin. It's what the drawn picture is checked against:
`ww world -reference`, `ww city -reference` and the others, compared in
CI.

## Virtualized geometry

Detailed meshes are drawn through virtualized geometry: cut into clusters
of up to 124 triangles at every level of detail, a compute pass picks each
copy's clusters at the detail its distance needs and leaves out what's
hidden behind nearer things, and their triangles stream in a page at a
time within a budget (`virtual_budget`). See [Models and
scans](models.md#virtual-geometry).

## Under the hood

- `rendergraph` plans a frame's passes from the images and buffers each
  writes and reads, drops what nothing shown needs, and works out each
  transition; `rendergraph_vk` runs the plan with the barriers it
  implies. Every pass is timed on the GPU; see [Profiling](profiling.md).
- `vkcontext` keeps one timeline semaphore counting the GPU's finished
  work: a frame waits only for its own slot's last frame, and what's no
  longer needed is freed once the frames using it are done.
- `skin_vk` bends skinned meshes in a compute pass, each one's posed
  vertices written to a buffer of the frame's own.
- `accel_vk` keeps the acceleration structures rays are traced through: a
  bottom level for every mesh, terrain cell and virtual mesh at full
  detail, one refitted for each skinned copy every frame, and a top level
  over everything drawn.
- Shaders are written once in `shaders/`; see
  [Building](building.md#shaders).
