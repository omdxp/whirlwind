<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.render3d_vk

Draws lit 3D meshes on Vulkan with glTF's metallic-roughness materials.
A frame's camera and light go in a uniform buffer, one per frame slot,
as descriptor set 0; each material's four textures (base color,
metallic-roughness, normal and emissive) are set 1; each draw pushes its
model matrix and the material's factors. Draws are queued during the
frame and recorded in the render graph pass that owns the depth image.
Where the GPU has ray queries, the sun's shadows are traced through the
scene's acceleration structures (see `accel_vk`). Elsewhere the sun casts
shadows through three cascades side by side in one shadow map, drawn by a
pass of their own ahead of the scene; virtual meshes, which don't move,
cast into a second map kept from frame to frame, a cascade drawn again
only when it or they change.

## MATERIAL_TEXTURES

```fun
pub const num MATERIAL_TEXTURES = 5;
```

Textures a material binds: base color, metal and roughness, normal,
emission and sheen.

## MAX_INSTANCES

```fun
pub const num MAX_INSTANCES   = 65536;
```

Copies of meshes a frame can draw, each held once however many passes
draw it.

## SUN_ANGULAR_RADIUS

```fun
pub const f32 SUN_ANGULAR_RADIUS = 0.004654;
```

The sun's angular radius, in radians, as seen from the ground: the size
of the disc ray-traced shadows take their rays toward, which sets how
their penumbrae widen with distance from what casts them.

## MAX_LIGHTS

```fun
pub const num MAX_LIGHTS      = 1024;
```

Point lights a frame can have.

## PROBE_FACE

```fun
pub const num PROBE_FACE        = 16;
```

## MAX_REFLECTIONS

```fun
pub const num MAX_REFLECTIONS   = 4;
```

Reflection probes at most, and the size of each face they capture, in
texels; `surface.glsl` reads them as these.

## REFLECTION_FACE

```fun
pub const num REFLECTION_FACE   = 128;
```

## SHADOW_SIZE

```fun
pub const num SHADOW_SIZE = 2048;
```

Texels across one shadow cascade; the shadow map holds three side by
side.

## GpuMesh

```fun
pub compound GpuMesh {
  GpuBuffer      vertices;
  GpuBuffer      indices;
  u32            index_count;
  // A sphere holding every vertex, as center and radius, for culling.
  f32[4]         bounds;
  // Where its vertices start in `vertices`, in bytes.
  u64            vertex_offset;
  u32            vertex_count;
  // For a skinned mesh, where its rest vertices start in the skinning's
  // shared buffers, -1 for a rigid one; and for a shaped one, where its
  // shape offsets start there and how many shapes it has, -1 and 0 for
  // none.
  num            skin_first;
  num            shape_first;
  num            shapes;
  // Where each copy of it drawn last frame was, for motion vectors;
  // shared with the bent copies of a skinned mesh made from it.
  MotionHistory* motion;
  // Its bottom level in the scene's acceleration structures, -1 where
  // rays aren't traced.
  num            blas;
}
```

A mesh's vertices and indices in GPU memory.

## GpuMaterial

```fun
pub compound GpuMaterial {
  u64                    set;
  num                    traced;
  u64[MATERIAL_TEXTURES] views;
  num                    layer;
  f32[4]                 base;
  f32[4]                 emissive;
  f32[4]                 params;
  f32[4]                 look;
  // The base colour texture's mean linear colour, and in w the
  // metal-roughness texture's mean metalness, for rays that shade what they
  // meet without reading its textures; 1 for none.
  f32[4]                 mean;
  // The emission texture's mean linear colour, for the same rays; 1 for
  // none.
  f32[4]                 glow_mean;
  // Where alpha below this leaves no surface, or 0; and whether both sides
  // are drawn.
  f32                    cutoff;
  flag                   double_sided;
  // How many times finer virtual geometry keeps it.
  f32                    detail;
}
```

A material's textures, as a descriptor set, as the first of their
four in the array path tracing reads, as their views, and for a
material a virtual part draws with, as its layer of virtual meshes'
textures (-1 for none); and its factors.

## GpuModel

```fun
pub compound GpuModel {
  Vec<GpuMesh>        meshes;
  // Each mesh's next lighter version, as its model lists them.
  Vec<Lighter>        lighter;
  Vec<GpuImage>       images;
  // Where each of `images` is among those shared.
  Vec<num>            shared;
  Vec<GpuMaterial>    materials;
  Vec<ModelPart>      parts;
  Vec<GpuVirtualPart> virtuals;
  // A sphere round all its plain parts.
  Vec3                middle;
  f32                 radius;
}
```

A model on the GPU: its meshes, the images its materials read, its
materials, the parts placing a mesh with a material, and its virtual
parts.

## Render3D

```fun
pub compound Render3D {
  VkContext*              ctx;
  // The acceleration structures shadows are traced through, nil where the
  // GPU takes the shadow maps.
  SceneAccel*             accel;
  GpuPipeline             pipe;
  // Drawing where copies that moved were last frame, and the frame's
  // number for their histories.
  GpuPipeline             motion_pipe;
  num                     motion_frame;
  // `pipe` drawing both sides, for light probes to tell when they're
  // inside something.
  GpuPipeline             probe_pipe;
  // `pipe` for copies whose material alpha cuts: both sides, and nothing
  // where alpha falls below the cutoff. Light probes draw them through it
  // too.
  GpuPipeline             masked_pipe;
  // The camera's view draws every copy's depth first, through these, and
  // then shades only what's nearest at each pixel, through the two after:
  // a tree's leaves lie many deep, each shaded with rays of its own.
  GpuPipeline             depth_pipe;
  GpuPipeline             depth_masked_pipe;
  GpuPipeline             seen_pipe;
  GpuPipeline             seen_masked_pipe;
  u64                     frame_layout;
  u64                     frame_pool;
  // One uniform buffer and descriptor set per frame slot.
  GpuBuffer[2]            frames;
  u64[2]                  frame_sets;
  // Each frame slot's instance buffer, and how many instances this frame
  // has written to it; then which of them each pass draws, and how many
  // are listed.
  GpuBuffer[2]            instance_buffers;
  num                     instance_count;
  GpuBuffer[2]            listed_buffers;
  num                     listed_count;
  // Whether copies past a frame's room were told of.
  flag                    told_full;
  // Each frame slot's point lights, and the cluster lists shared by all.
  GpuBuffer[2]            light_buffers;
  Vec<PointLightData>     lights;
  GpuBuffer               cluster_counts;
  GpuBuffer               cluster_lists;
  GpuPipeline             cluster_pipe;
  // Fog drawn through a volume, or nil where it couldn't be set up and
  // the fog is drawn over each surface instead.
  FogVolume*              fog_volume;
  // The sky Earth's atmosphere gives, drawn when `physical_sky` is on.
  Sky*                    sky;
  flag                    physical_sky;
  // How much of its stars are out.
  f32                     stars_shown;
  // The colour of the land under the sky beyond what's drawn, linear.
  Vec3                    land;
  // How much of that sky clouds cover, 0 for none, and how far they've
  // drifted, in metres; the clouds as the camera sees them, half the
  // frame's width and height, the pass marching them, and the buffer each
  // frame slot's sets point at.
  f32                     cloud_cover;
  Vec3                    cloud_drift;
  // A physical camera, when its f-number isn't 0: its shutter, seconds,
  // its film speed, and the distance it focuses at, metres.
  f32                     f_number;
  f32                     shutter;
  f32                     iso;
  f32                     focus;
  // How what's shown is graded.
  Grade                   look_graded;
  // How strongly the sun flares in the lens.
  f32                     flares;
  // How much water is on the lens, 0 to 1, and the seconds it's run.
  f32                     lens_water;
  f32                     lens_water_for;
  // How much of the signal the picture's sent by is lost, and the seconds.
  f32                     signal_lost;
  f32                     signal_for;
  // The sea, set up the first time it's drawn, whether it's drawn this
  // frame, and how: its height, the wind's x and z, and the time.
  Ocean*                  ocean;
  // The first of the sea's slots in the textures path tracing reads.
  num                     sea_textures;
  flag                    ocean_drawn;
  // Running water, once there's a bed for it; whether it's drawn this
  // frame, and the ribbon it goes on as past where it's simulated.
  River*                  river;
  flag                    river_drawn;
  GpuMesh*                river_beyond;
  f32[4]                  sea;
  GpuBuffer               cloud_view;
  u32                     cloud_view_w;
  u32                     cloud_view_h;
  GpuPipeline             clouds_pipe;
  u64[2]                  cloud_view_bound;
  // The world path traced rather than drawn, as a reference, where rays
  // are traced; what it was last frame, byte for byte, to start gathering
  // again when anything changes; and its length.
  Reference*              reference;
  flag                    path_traced;
  u8*                     last_scene;
  num                     last_scene_len;
  // Light probes: what each holds, the uniform buffer and set each face
  // captured this frame draws with (frame slot by face), the grid saying
  // where they are, the ones picked to capture this frame, and the
  // pipeline folding captures into what they hold.
  flag                    gi;
  GpuBuffer               probe_buffer;
  // What shading reads of the probes: their harmonics in four volume
  // textures, one texel a probe, sampled wrapping round, one level behind
  // the other.
  GpuImage[PROBE_VOLUMES] probe_volumes;
  u64                     probe_sampler;
  GpuBuffer[60]           probe_frames;
  u64[60]                 probe_sets;
  ProbeGrid               probe_grid;
  ProbeGrid               far_probes;
  Vec<PickedProbe>        picked;
  GpuPipeline             gi_pipe;
  u64                     gi_layout;
  u64                     gi_pool;
  u64[2]                  gi_sets;
  // Where rays are traced, probes gathered by them instead: the gathering
  // pass's own set and the folding pass's, each frame slot's, the probes
  // picked, and what each gathered.
  GpuPipeline             trace_probe_pipe;
  GpuPipeline             store_probe_pipe;
  u64                     trace_probe_layout;
  u64                     store_probe_layout;
  u64                     trace_probe_pool;
  u64[2]                  trace_probe_sets;
  u64[2]                  store_probe_sets;
  GpuBuffer[2]            picked_buffers;
  GpuBuffer               gathered;
  // Instances and draw calls the camera's pass drew last frame.
  num                     drawn;
  num                     calls;
  Mat4                    view_proj;
  // Temporal anti-aliasing: on, the frames drawn so far with it, the
  // camera of the frame before (without its nudge) and whether there is
  // one, and this frame's clip space to the last's.
  flag                    taa;
  // The share of the window's width and height the world is drawn at,
  // anti-aliasing filling in the rest over frames.
  f32                     render_scale;
  // How much of textures is kept.
  Level                   textures;
  // What builds the picture up, how crisp it's made, and, unless that's
  // the engine's own anti-aliasing, the library that does.
  Upscaling               upscaling;
  f32                     crisper;
  Upscaler                upscaler;
  // Whether the camera's somewhere else altogether than last frame.
  flag                    cut;
  Quality                 quality_now;
  num                     taa_frame;
  Mat4                    prev_view_proj;
  // What the camera sees, from `view_proj`.
  Frustum                 view;
  flag                    has_prev;
  Mat4                    reproject;
  Vector2                 jitter;
  u64                     material_layout;
  u64                     material_pool;
  u64                     sampler;
  // What a material without a texture samples: white for colors and
  // factors, and a normal pointing straight out.
  GpuImage                white;
  GpuImage                flat;
  // Every material's four textures as path tracing reads them, the plain
  // ones first; the first slots of groups freed with their models, to use
  // again; and how many times they changed, for each frame slot's set to
  // catch up with.
  Vec<u64>                traced_views;
  Vec<u32>                traced_layouts;
  Vec<num>                traced_free;
  num                     traced_version;
  // The version of the traced textures each frame slot's set points at.
  num[2]                  frame_texture_versions;
  // Last frame as anti-aliasing kept it, or 0 for none this frame, and
  // the view each frame slot's sets point at.
  u64                     last_frame;
  u64[2]                  last_frame_written;
  // The reflection probes' boxes, which is captured next, their faces'
  // image, or 0 for none this frame, and the view each frame slot's sets
  // point at.
  Vec<ReflectionBox>      reflections;
  num                     reflection_next;
  u64                     reflection_view;
  u64[2]                  reflection_written;
  u64                     plain_set;
  // Draws depth alone, from the light, into the shadow map; and the same
  // for copies whose material alpha cuts, cut as they're drawn.
  GpuPipeline             shadow_pipe;
  GpuPipeline             shadow_masked_pipe;
  // Draws the sky behind everything else.
  GpuPipeline             sky_pipe;
  // What comes down from the sky, mixed over the frame, and whether that's
  // left for after this frame's anti-aliasing.
  GpuPipeline             fall_pipe;
  flag                    falls_last;
  // Whether it's said a skinned part was left out for want of room.
  flag                    told_unbent;
  // Whether it's said a virtual mesh's material found no texture layer.
  flag                    told_unlayered;
  // The clouds over what's drawn, from above their base.
  GpuPipeline             clouds_over_pipe;
  // Decodes models' images, once one with any is uploaded.
  JobSystem*              decoders;
  // The images models hold, whichever of them read each.
  Vec<SharedImage>        shared;
  // What reads them again at another size, once any is; and whether they're
  // all the size asked for.
  ImageReader*            reader;
  flag                    images_fit;
  u64                     shadow_sampler;
  // The shadow maps each frame slot's descriptor set samples: the one
  // drawn every frame, and the one kept.
  u64[2]                  shadow_views;
  u64[2]                  kept_views;
  // Where the cascades stay put, and what the kept map holds: each
  // cascade's view as drawn, the virtual meshes' draws it was drawn
  // with, the kept map it was drawn into, and which cascades this frame
  // draws again.
  CascadeAnchors          anchors;
  Mat4[3]                 kept_cascades;
  // What each cascade saw when what moves was last drawn into it, and the
  // map that was.
  Mat4[CASCADES]          shadow_cascades;
  u64                     shadow_image;
  num                     kept_draws;
  u64                     kept_image;
  num                     redraw;
  Cascades                cascades;
  // The way the sun's light travels, and its colour: above the air with
  // the atmosphere on, as it reaches the ground otherwise.
  Vec3                    sun;
  Vec3                    sun_color;
  // How far shadows reach, or 0 for the whole view.
  f32                     shadow_reach;
  FrameBlock              block;
  DrawList                draws;
  // What `MeshId` and `ModelId` handles index: each mesh and model where it
  // stays put while frames queue draws of it, nil once unloaded.
  Vec<GpuMesh*>           meshes;
  Vec<GpuModel*>          models;
  GpuSkinning*            skinning;
  // This frame's bent copies of skinned meshes, drawn like any other.
  GpuMesh[MAX_BENT_DRAWS] bent_meshes;
  num                     bent_count;
  // Virtual meshes, in the pool they share, the copies queued of them
  // this frame, and what `VirtualId` handles index, nil once unloaded.
  GpuVirtualGeometry*     virtual_geometry;
  Vec<VirtualDraw>        virtual_draws;
  // What the probes see of those, where they're drawn and not traced.
  DrawList                light_draws;
  Vec<GpuMesh>            light_meshes;
  // Frames whose draws have been queued so far.
  num                     queued_frames;
  Vec<GpuVirtualMesh*>    virtual_meshes;
  // Virtual meshes' textures, and the material set reading them.
  VirtualTextures*        virtual_textures;
  // What packs images as they're loaded, or nil where they're left as
  // they are.
  ImagePacker*            packer;
  u64                     virtual_set;
  // One over the tangent of half the vertical field of view.
  f32                     focal;
}
```

### Render3D.render_size

```fun
pub render_size(u32* width, u32* height)
```

The size the world is drawn at: the window's, scaled by the render
scale.

### Render3D.upscaler_for

```fun
pub upscaler_for(u32 width, u32 height) Option<Upscaler>
```

What builds the picture up to `width` by `height` instead of the
engine's own anti-aliasing, ready to, or none.

### Render3D.upscale_frame

```fun
pub upscale_frame() UpscaleFrame
```

How this frame was drawn, for an upscaler, its images and its sizes
aside.

### Render3D.nudge

```fun
pub nudge() Vector2
```

This frame's nudge of the camera, in clip space.

### Render3D.temporal

```fun
pub temporal() flag
```

Whether the world is anti-aliased over time, and from this frame's
clip space to the last's for that.

### Render3D.reprojection

```fun
pub reprojection() Mat4
```

### Render3D.camera

```fun
pub camera(Mat4 view_proj, Vec3 eye)
```

Sees the world through `view_proj` from `eye`, with no shadows.

### Render3D.probes_on

```fun
pub probes_on() flag
```

Whether the world is lit by light probes, and the buffer they're in.

### Render3D.probe_storage

```fun
pub probe_storage() u64
```

### Render3D.record_probes

```fun
pub record_probes()
```

Records, in the pass drawing into the probe faces image, each picked
probe's six faces side by side, `PROBE_FACE` texels each: what's
queued and the sky, lit by the sun and the probes as they are, so
light bounces on from capture to capture.

### Render3D.record_probe_light

```fun
pub record_probe_light(u64 faces)
```

Records, in the compute pass after the capture, the folding of the
probe faces in image view `faces` into what each picked probe holds.

### Render3D.record_probe_rays

```fun
pub record_probe_rays()
```

Records, in the compute pass gathering light probes by rays, this
frame's picked probes gathered through the scene's acceleration
structure, then folded into what each holds and written to the
volumes.

### Render3D.use_shadow_maps

```fun
pub use_shadow_maps(u64 moving, u64 kept)
```

Samples `moving` as the shadow map of what may move, and `kept` as
the one kept from frame to frame, from this frame on.

### Render3D.begin_frame

```fun
pub begin_frame()
```

Drops the last frame's draws, instances and point lights.

### Render3D.cluster_buffers

```fun
pub cluster_buffers(u64* counts, u64* lists)
```

The cluster lists, as the render graph tracks them.

### Render3D.sky_on

```fun
pub sky_on() flag
```

Whether the sky is drawn from the atmosphere, and the sky from the
camera it gathers each frame, for the render graph to order its
readers by.

### Render3D.sky_buffer

```fun
pub sky_buffer() u64
```

### Render3D.record_sky_view

```fun
pub record_sky_view()
```

Records, in the compute pass being recorded, the sky the camera sees
this frame.

### Render3D.flare_now

```fun
pub flare_now(f32 aspect) Flare
```

The sun as it flares in the lens this frame, `aspect` the frame's
width over its height; with no strength while it's behind the camera.

### Render3D.graded_as

```fun
pub graded_as() Grade
```

How what's shown is graded.

### Render3D.camera_lens

```fun
pub camera_lens(f32 frame_seconds) CameraLens
```

What the camera does to the frame, `frame_seconds` long: its own
exposure, vignetting, depth of field and motion blur when it's a
physical camera, nothing otherwise.

### Render3D.near_far

```fun
pub near_far(f32* near, f32* far)
```

The camera's near and far planes, metres.

### Render3D.ocean_on

```fun
pub ocean_on() flag
```

Whether the sea is drawn this frame, and its vertices, which its pass
moves and the world's pass and the traced scene read.

### Render3D.ocean_vertices

```fun
pub ocean_vertices() u64
```

### Render3D.record_ocean

```fun
pub record_ocean()
```

Records, in the compute pass being recorded, this frame's waves and the
sea's surface round the camera.

### Render3D.river_on

```fun
pub river_on() flag
```

Whether running water is drawn this frame, and the camera's under it, or
its lens may be in it; and the buffer its passes are ordered by.

### Render3D.river_over

```fun
pub river_over() flag
```

### Render3D.river_sees_through

```fun
pub river_sees_through() flag
```

Whether it's all water the camera sees through, not air.

### Render3D.river_buffer

```fun
pub river_buffer() u64
```

### Render3D.record_river

```fun
pub record_river()
```

Records, in the compute pass being recorded, the river moved on to this
frame.

### Render3D.river_drawn_over

```fun
pub river_drawn_over(u64 world, u64 depth, u64 behind, u64 behind_again)
```

The images the river's drawn over this frame (see `River.drawn_over`).

### Render3D.record_river_behind

```fun
pub record_river_behind()
```

### Render3D.record_river_surface

```fun
pub record_river_surface()
```

### Render3D.record_river_under

```fun
pub record_river_under()
```

### Render3D.clouds_drawn

```fun
pub clouds_drawn() flag
```

Whether clouds are marched for the camera this frame, and the buffer
they're marched into, half the frame's width and height, for the
render graph to order its readers by.

### Render3D.cloud_view_buffer

```fun
pub cloud_view_buffer() u64
```

### Render3D.record_clouds

```fun
pub record_clouds()
```

Records, in the compute pass being recorded, the clouds the camera
sees, at half the frame's size, this frame slot's sets pointed at
them first: the frames that used the slot before are done.

### Render3D.tracing_reference

```fun
pub tracing_reference() flag
```

Whether the world is path traced this frame rather than drawn.

### Render3D.reference_buffer

```fun
pub reference_buffer() u64
```

The light path tracing gathers at each pixel, for the render graph to
order its passes by, or 0 when there's no memory for it.

### Render3D.screen_history

```fun
pub screen_history(u64 view)
```

Last frame as anti-aliasing kept it, image view `view`, its colour
and in alpha one less its depth, for surfaces to find what they
reflect where rays aren't traced; 0 when there's none this frame.

### Render3D.reflections_on

```fun
pub reflections_on() flag
```

Whether reflection probes are placed.

### Render3D.reflection_faces

```fun
pub reflection_faces(u64 view)
```

The reflection probes' faces image this frame, or 0 for none.

### Render3D.record_reflections

```fun
pub record_reflections()
```

Records, in the pass drawing into the reflection probes' faces image,
the next probe's six faces in its row, `REFLECTION_FACE` texels each:
what's queued and the sky, lit as the light probes' faces are.

### Render3D.record_reference_trace

```fun
pub record_reference_trace()
```

Records, in the compute pass being recorded, one more path a pixel,
started again when anything seen changed since last frame.

### Render3D.record_reference

```fun
pub record_reference()
```

Records, in the pass being recorded, the light path tracing gathered,
averaged, over the world's image.

### Render3D.fog_volume_on

```fun
pub fog_volume_on() flag
```

### Render3D.fog_buffer

```fun
pub fog_buffer() u64
```

### Render3D.prepare_fog

```fun
pub prepare_fog(u64 depth)
```

Points the fog's passes at the world's depth in image view `depth`,
before either is recorded.

### Render3D.record_fog_light

```fun
pub record_fog_light()
```

Records, in a compute pass after the shadow maps are drawn, the fog
volume lit and gathered.

### Render3D.record_fog

```fun
pub record_fog()
```

Records, in a pass drawing into the world after it's shaded, the fog
volume laid over it.

### Render3D.record_clusters

```fun
pub record_clusters()
```

Records, in the compute pass being recorded, the listing of each
cluster's point lights.

### Render3D.virtual_buffers

```fun
pub virtual_buffers(u64* picked, u64* draw, u64* seen, u64* indices, u64* indexed)
```

The buffers the virtual geometry's culling passes write and the world
passes draw from, and the visibility both culling passes keep, as the
render graph tracks them.

### Render3D.record_virtual_occlusion

```fun
pub record_virtual_occlusion(u64 depth_view)
```

Records, in the compute pass being recorded, the depth pyramid built
from depth image `depth_view` and the picking of the virtual meshes'
clusters it doesn't hide that the world pass didn't draw.

### Render3D.queue_virtual_copies

```fun
pub queue_virtual_copies()
```

Records, in the compute pass being recorded, the start of the
virtual meshes' frame: every copy queued, and the clusters each shadow
cascade draws picked. A copy out of the camera's view still casts its
shadow into it, so none are left out here; the GPU tests every
cluster. Returns what went wrong, or "".
Hands this frame's queued copies of virtual meshes to their pool,
each with its instance written first in this frame slot's buffer, for
every pass after to pick their clusters from. Called once the frame's
draws are queued, before any of its passes is recorded.

### Render3D.record_virtual_shadow_culling

```fun
pub record_virtual_shadow_culling() str
```

Records the frame's first virtual geometry pass: the pages it streams
in, the clusters each copy may draw, and, with shadow maps, those each
cascade drawn again this frame picks. Where shadows are traced no
cascade is drawn, and the pass is only that setup.

### Render3D.record_virtual_culling

```fun
pub record_virtual_culling()
```

Records, in the compute pass being recorded, the picking of the
clusters this frame draws first of the virtual meshes in view: those
seen last frame.

### Render3D.record_skinning

```fun
pub record_skinning()
```

Records this frame's skinning into the compute pass being recorded.

### Render3D.traces

```fun
pub traces() flag
```

Whether shadows are traced through the scene's acceleration structures
rather than drawn into shadow maps.

### Render3D.prepare_tracing

```fun
pub prepare_tracing() u64
```

This frame's queued copies made the top level's instances: rigid ones
through their mesh's bottom level, bent ones through one refitted to
their pose, virtual ones through their mesh's at full detail. The top
level is then given room for them and bound in this frame slot's sets.
Called once the frame's draws are queued, before any of its passes is
recorded. Returns the buffer holding the top level, for the render
graph to order its build and traces by, or 0 when rays aren't traced.

### Render3D.record_tracing

```fun
pub record_tracing()
```

Records this frame's acceleration structure builds into the pass being
recorded.

### Render3D.bent_vertices

```fun
pub bent_vertices() u64
```

The buffer this frame's bent vertices are written to.

### Render3D.record_shadows

```fun
pub record_shadows()
```

Records the queued draws' depth from the sun into each cascade's part
of the shadow map drawn every frame, in the pass being recorded: what
each cascade sees, one instanced draw per mesh. Virtual meshes cast
into the kept map instead (`record_kept_shadows`).

### Render3D.record_kept_shadows

```fun
pub record_kept_shadows()
```

Records, into the kept shadow map's pass being recorded, the virtual
meshes' shadows in each cascade drawn again this frame, that
cascade's part of the map cleared first; the others keep what they
hold.

### Render3D.kept_redraws

```fun
pub kept_redraws() num
```

Cascades of the kept shadow map drawn again in a recent frame.

### Render3D.record

```fun
pub record()
```

Records the queued draws into the pass being recorded: what the
camera sees, one instanced draw per mesh and material, and the
virtual meshes' clusters seen last frame. `record_late` finishes the
frame.

### Render3D.record_late

```fun
pub record_late()
```

Records into the pass being recorded, after `record` and the
occlusion test, the virtual meshes' clusters found only by that, then
the sky; or, when they're drawn into the visibility buffer, only the
clusters, `record_shading` drawing the rest.

### Render3D.falling

```fun
pub falling() flag
```

Whether anything comes down from the sky where the camera is.

### Render3D.falls_after

```fun
pub falls_after(flag after)
```

Says whether this frame's falling things are drawn on their own, by
`record_falling`, once anti-aliasing is done: each is somewhere else
every frame, and blended into the frames before it would be gone.

### Render3D.record_falling

```fun
pub record_falling()
```

Records, in the pass being recorded, what comes down from the sky.

### Render3D.visibility

```fun
pub visibility() flag
```

Whether virtual meshes are drawn into a visibility buffer and shaded
from it in a pass of their own.

### Render3D.visibility_buffer

```fun
pub visibility_buffer() u64
```

The visibility buffer, sized to the frame drawn, or 0 when there is
none.

### Render3D.record_motion

```fun
pub record_motion() num
```

Records into the pass being recorded, its depth what the world drew,
where each copy that moved since last frame was then, drawn where it
is now and seen: a rigid copy through its last model matrix, a bent
one from its last pose too. Returns how many it drew.

### Render3D.record_shading

```fun
pub record_shading()
```

Records into the pass being recorded, after `record_late`, the
shading of what the visibility buffer holds, then the sky.

### Render3D.over_clouds

```fun
pub over_clouds() flag
```

Whether the eye is up among the clouds or over them, so they lie over
the world rather than behind it.

### Render3D.record_clouds_over

```fun
pub record_clouds_over()
```

The clouds over the world and the fog lying on it, seen from up there.

### Render3D.free

```fun
pub free()
```

Frees everything, once the GPU is done with it.

### Render3D.upload_mesh

```fun
pub upload_mesh(MeshData* m) Result<MeshId, str>
```

### Render3D.unload_mesh

```fun
pub unload_mesh(MeshId mesh)
```

### Render3D.upload_model

```fun
pub upload_model(Model* m) Result<ModelId, str>
```

### Render3D.upload_models

```fun
pub upload_models(Model* first, num count) Result<Vec<ModelId>, str>
```

### Render3D.unload_model

```fun
pub unload_model(ModelId model)
```

### Render3D.upload_virtual

```fun
pub upload_virtual(VirtualPages* pages) Result<VirtualId, str>
```

### Render3D.unload_virtual

```fun
pub unload_virtual(VirtualId mesh)
```

### Render3D.look

```fun
pub look(Mat4 view, f32 fov, f32 aspect, f32 near, f32 far, Vec3 eye)
```

### Render3D.light

```fun
pub light(Vec3 dir, Vec3 color)
```

### Render3D.atmosphere

```fun
pub atmosphere(flag on, Vec3 land)
```

### Render3D.stars

```fun
pub stars(f32 shown)
```

### Render3D.season

```fun
pub season(Season now)
```

### Render3D.rain

```fun
pub rain(f32 falling, f32 wet, f32 seconds)
```

### Render3D.reflection_box

```fun
pub reflection_box(Vec3 lo, Vec3 hi, Vec3 at)
```

### Render3D.physical_camera

```fun
pub physical_camera(f32 f_number, f32 shutter, f32 iso, f32 focus)
```

### Render3D.wet_lens

```fun
pub wet_lens(f32 amount, f32 seconds)
```

### Render3D.weak_signal

```fun
pub weak_signal(f32 lost, f32 seconds)
```

### Render3D.lens_flare

```fun
pub lens_flare(f32 strength)
```

### Render3D.grade

```fun
pub grade(Grade look)
```

### Render3D.river

```fun
pub river(RiverBed* bed) flag
```

### Render3D.draw_river

```fun
pub draw_river(MeshId beyond, f32 seconds)
```

### Render3D.splash

```fun
pub splash(Vec3 at, f32 radius, f32 push)
```

### Render3D.hull

```fun
pub hull(Mat4 world, f32 length, f32* widths)
```

### Render3D.draw_ocean

```fun
pub draw_ocean(f32 level, Vec3 wind, f32 seconds)
```

### Render3D.whirlpool

```fun
pub whirlpool(Vec3 at, f32 radius, f32 strength, f32 turned)
```

### Render3D.clouds

```fun
pub clouds(f32 coverage, Vec3 drift)
```

### Render3D.fog

```fun
pub fog(f32 density, f32 falloff)
```

### Render3D.global_illumination

```fun
pub global_illumination(f32 spacing)
```

### Render3D.quality

```fun
pub quality(Quality q)
```

### Render3D.render_scale

```fun
pub render_scale(f32 scale)
```

### Render3D.texture_detail

```fun
pub texture_detail(Level level)
```

### Render3D.upscaling

```fun
pub upscaling(Upscaling how, f32 crisper) flag
```

### Render3D.antialiasing

```fun
pub antialiasing(flag on)
```

### Render3D.path_trace

```fun
pub path_trace(flag on) flag
```

### Render3D.reference_paths

```fun
pub reference_paths() num
```

### Render3D.shadow_distance

```fun
pub shadow_distance(f32 metres)
```

### Render3D.sky

```fun
pub sky(Vec3 zenith, Vec3 horizon, Vec3 ground)
```

### Render3D.point_light

```fun
pub point_light(Vec3 pos, Vec3 color, f32 range)
```

### Render3D.draw

```fun
pub draw(MeshId mesh, Mat4 world, Vec3 color)
```

### Render3D.draw_surface

```fun
pub draw_surface(MeshId mesh, Mat4 world, Vec3 color, f32 metallic, f32 roughness)
```

### Render3D.draw_water

```fun
pub draw_water(MeshId mesh, Mat4 world, f32 width, f32 speed, f32 seconds)
```

### Render3D.draw_glow

```fun
pub draw_glow(MeshId mesh, Mat4 world, Vec3 color)
```

### Render3D.draw_model

```fun
pub draw_model(ModelId model, Mat4 world)
```

### Render3D.draw_plant

```fun
pub draw_plant(ModelId model, Mat4 world, f32 share, f32 give)
```

### Render3D.wind

```fun
pub wind(f32 x, f32 z, f32 seconds)
```

### Render3D.draw_material

```fun
pub draw_material(MeshId mesh, ModelId model, num material, Mat4 world)
```

### Render3D.draw_skinned

```fun
pub draw_skinned(
  ModelId model,
  Mat4    world,
  Mat4*   joints,
  num     count,
  f32*    shapes,
  num     shape_count
)
```

### Render3D.draw_virtual

```fun
pub draw_virtual(VirtualId mesh, Mat4 world, Vec3 color)
```

### Render3D.virtual_budget

```fun
pub virtual_budget(num bytes)
```

### Render3D.virtual_loaded

```fun
pub virtual_loaded() num
```

### Render3D.occlusion_culling

```fun
pub occlusion_culling(flag on)
```

### Render3D.drawn_clusters

```fun
pub drawn_clusters() num
```

### Render3D.shadow_clusters

```fun
pub shadow_clusters() num
```

### Render3D.drawn_meshes

```fun
pub drawn_meshes() num
```

### Render3D.draw_calls

```fun
pub draw_calls() num
```

## render3d_new

```fun
pub fun render3d_new(VkContext* c) Result<Render3D*, str>
```

Sets up 3D drawing on `c`.
