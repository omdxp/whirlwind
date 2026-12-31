<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.scene3d

What game code draws a 3D world through, whichever renderer runs
underneath: `Render3D` on Vulkan today. Each renderer implements this
shape, so the compiler holds it to the contract; scene3d_host picks one
at build time, so scenes call it directly rather than through the shape,
and swapping renderers, Whirlwind's own included, is one line.

Meshes and models are uploaded once and drawn by handle each frame; a
frame's draws are queued between the window's begin and end and drawn
together.

## MeshId

```fun
pub compound MeshId {
  u32 id;
}
```

A mesh as the renderer that uploaded it knows it.

## ModelId

```fun
pub compound ModelId {
  u32 id;
}
```

A model, its meshes and materials, as the renderer that uploaded it
knows it.

## VirtualId

```fun
pub compound VirtualId {
  u32 id;
}
```

A virtual mesh, its clusters at every level of detail, as the renderer
that uploaded it knows it.

## Grade

```fun
pub compound Grade {
  Vec3 shadows;
  Vec3 highlights;
  f32  contrast;
  f32  saturation;
}
```

How a frame's colours are graded, as film is: what its dark and its
bright parts are multiplied by, the contrast about middle grey, and how
saturated it is, 1 leaving each as it was.

## grade_none

```fun
pub fun grade_none() Grade
```

A grade that changes nothing.

## Season

```fun
pub compound Season {
  f32 snow_line;
  f32 turned;
  f32 bare;
  f32 litter;
  f32 bloom;
  f32 snowing;
  f32 shedding;
  f32 petals;
}
```

The time of year, on what it changes. Snow lies on what's open to the
sky, down to `snow_line` metres up; broad leaves have turned by `turned`
and that share `bare` of them is down, `litter` of them lying about;
blossom and new grass are out by `bloom`. `snowing` snow, `shedding`
leaves and `petals` come down. Each but the first is from 0 to 1.

## NO_SNOW

```fun
pub const f32 NO_SNOW = 1000000;
```

How high snow lies down to where there's none.

## season_summer

```fun
pub fun season_summer() Season
```

High summer: everything green, and nothing coming down.

## Scene3D

```fun
pub shape Scene3D {
  // Uploads a mesh to draw by handle.
  upload_mesh(MeshData* m) Result<MeshId, str>;
  // Frees a mesh once nothing drawing it is in flight.
  unload_mesh(MeshId mesh);
  upload_model(Model* m) Result<ModelId, str>;
  // Uploads the `count` models from `first` on, their images read many
  // models' at a time: a good deal quicker than one after another.
  upload_models(Model* first, num count) Result<Vec<ModelId>, str>;
  unload_model(ModelId model);
  // Uploads the virtual mesh cut into `pages`, drawn each frame only as
  // finely as each part of it is seen, its pages loaded as they're
  // needed; `pages` must outlive it.
  upload_virtual(VirtualPages* pages) Result<VirtualId, str>;
  unload_virtual(VirtualId mesh);

  // Sees the world from `eye` through `view` and a perspective of vertical
  // field of view `fov` (radians) and `aspect`, from `near` to `far`.
  look(Mat4 view, f32 fov, f32 aspect, f32 near, f32 far, Vec3 eye);
  // The sun: the way its light travels and its linear color, as it
  // reaches the ground, or with the atmosphere on, above the air.
  light(Vec3 dir, Vec3 color);
  // Draws the sky from Earth's atmosphere rather than the colours `sky`
  // gives: lit by the sun where it is, blue by day and reddening low, and
  // the sun's light reaching the ground what the air lets through. `land`
  // is the sRGB colour of the ground beyond what's drawn, out to the
  // horizon, so it meets the scene's own.
  atmosphere(flag on, Vec3 land);
  // Has the stars in that sky, from 0 for none to 1 for all of them: by
  // night `light` is the moon's, dim and from where that is.
  stars(f32 shown);
  // Draws `mesh` placed by `world` as flowing water, a river made by
  // `river_mesh`: `width` metres wide, flowing at `speed` metres a second,
  // `seconds` along, its ripples drifting downstream and foam along its
  // banks.
  draw_water(MeshId mesh, Mat4 world, f32 width, f32 speed, f32 seconds);
  // Fills `bed` with running water, simulated on the GPU from then on:
  // it heaps up before what stands in it, parts and eddies behind, foams
  // and throws spray where it breaks, and is seen through to the bed where
  // it's shallow. False when the GPU has no room for it.
  river(RiverBed* bed) flag;
  // Draws that river this frame, moved on to `seconds`, and `beyond`, a
  // ribbon made by `river_mesh`, as the same water past the stretch that's
  // simulated. Rain falling rings it all over; seen from under it, the
  // world is dim with the water between.
  draw_river(MeshId beyond, f32 seconds);
  // Something strikes the river at `at` this frame, `radius` metres wide,
  // pushing it down `push` metres: rings spread from it.
  splash(Vec3 at, f32 radius, f32 push);
  // Keeps the river out of a boat afloat on it this frame: `world` places
  // it, its bow along x, `length` metres long at the water, half as wide
  // there as the `HULL_WIDTHS` of `widths`, evenly spaced from its stern to
  // its bow. At most 16 a frame.
  hull(Mat4 world, f32 length, f32* widths);
  // Sees through a physical camera: its aperture as an f-number, its
  // shutter in seconds and its film speed set the exposure, as a camera's
  // would, rather than the frame's brightness, and it focuses `focus`
  // metres away, everything nearer or further blurred as that aperture
  // blurs it, what moves smeared while the shutter is open, and the
  // corners a little darker. An f-number of 0, as to begin with, is a
  // pinhole: everything sharp and exposure that adapts, what moves still
  // smeared by its shutter.
  physical_camera(f32 f_number, f32 shutter, f32 iso, f32 focus);
  // How strongly the sun flares in the lens while it's in the frame, or
  // just off it, going out as something covers it: about 1 is strong, and
  // 0, as to begin with, is none.
  lens_flare(f32 strength);
  // Water on the lens, `amount` from 0, dry as to begin with, to 1, just
  // out of the water: beads and running drops that bend what's seen
  // through them, moving by `seconds`.
  wet_lens(f32 amount, f32 seconds);
  // Shows the world as sent by a camera whose signal is failing, `lost` of
  // it from 0, all there, to 1, `seconds` being the clock it flickers by.
  weak_signal(f32 lost, f32 seconds);
  // Grades what's shown as `look` says, from the next frame on.
  grade(Grade look);
  // Places a reflection probe: an axis-aligned box from `lo` to `hi`, as
  // a street between buildings is, that smooth surfaces in it reflect as
  // seen from `at` inside it, lined up with its walls, where rays aren't
  // traced and what they reflect is off screen. Up to four; placing the
  // same box again changes nothing.
  reflection_box(Vec3 lo, Vec3 hi, Vec3 at);
  // Draws the sea this frame, its surface at height `level`, its waves
  // raised by `wind` (x and z, metres a second, its length how hard it
  // blows), `seconds` into their motion: open ocean to the horizon, its
  // waves simulated on the GPU, choppy where the wind is strong, foaming
  // where they break.
  draw_ocean(f32 level, Vec3 wind, f32 seconds);
  // A whirlpool in the sea from here on, its middle at `at`, its water
  // drawn down within `radius` metres and winding in from past that,
  // `strength` from 0, none, to 1, and `turned` radians round, which is
  // for the caller to add to.
  whirlpool(Vec3 at, f32 radius, f32 strength, f32 turned);
  // Rain falling, `falling` from 0, none as to begin with, to 1, pouring,
  // on things `wet` from 0, dry, to 1, soaked, puddles gathered where the
  // ground dips; `seconds` it has fallen, moving the drops and the rings
  // where they land.
  rain(f32 falling, f32 wet, f32 seconds);
  // Makes it the season `now`, high summer to begin with; what comes down
  // moves by the seconds `rain` was last given.
  season(Season now);
  // Clouds in the atmosphere's sky, covering `coverage` of it, from 0,
  // clear as to begin with, to 1, overcast, `drift` metres from where they
  // started: moved on with time, it's the wind. They shade what's under
  // them and dim the sky's light.
  clouds(f32 coverage, Vec3 drift);
  // How far from the eye the sun casts shadows, so a view that reaches
  // far keeps them sharp up close; 0, as to begin with, is as far as the
  // view reaches.
  shadow_distance(f32 metres);
  // Smooths edges and fine detail by blending each frame with the ones
  // before it, the camera nudged a fraction of a pixel differently each
  // time; on to begin with.
  antialiasing(flag on);
  // Draws the world at `scale` of the window's width and height, from
  // a quarter up to 1 as to begin with, anti-aliasing building the whole
  // picture back up over frames: far fewer pixels shaded for about the
  // same look.
  render_scale(f32 scale);
  // Has `how` build the picture up from the next frame on, the engine's own
  // anti-aliasing to begin with, and what it builds made `crisper`, from 0,
  // left as it is, to 1, where it can. False when `how` isn't on this
  // machine, which leaves all as it was.
  upscaling(Upscaling how, f32 crisper) flag;
  // Keeps textures of what's uploaded from here on as large as `level`
  // says: all of them, High, to begin with, half as wide and tall for
  // Medium and a quarter for Low, but for those already small.
  texture_detail(Level level);
  // The megabytes the textures uploaded would take kept at `level`.
  texture_memory(Level level) f32;
  // Gives the picture as much as `q` says from the next frame on, all
  // there is to begin with.
  quality(Quality q);
  // Path traces the world rather than drawing it: one path a pixel each
  // frame, gathered while nothing changes, converging on the light the
  // scene really gives, to check the drawn picture against. False where
  // the GPU doesn't trace rays.
  path_trace(flag on) flag;
  // Paths each pixel has gathered since the scene last changed, or 0 when
  // the world isn't path traced.
  reference_paths() num;
  // Lights the world with what it bounces about, gathered by light probes
  // `spacing` metres apart round the camera, a few captured each frame;
  // 0, as to begin with, lights it by the sky alone.
  global_illumination(f32 spacing);
  // Height fog, `density` thick per metre at height zero and thinning by
  // `falloff` per metre going up, coloured by the sky behind it; a
  // density of 0, as to begin with, is none.
  fog(f32 density, f32 falloff);
  // The sky's colors overhead, at the horizon and below it.
  sky(Vec3 zenith, Vec3 horizon, Vec3 ground);
  // A point light for this frame.
  point_light(Vec3 pos, Vec3 color, f32 range);

  // Queues `mesh` placed by `world` in plain sRGB `color`, a little rough
  // and not metal.
  draw(MeshId mesh, Mat4 world, Vec3 color);
  // Queues `mesh` as `draw` does, `metallic` and `roughness` from 0 to 1:
  // a polished floor, say, or brushed steel.
  draw_surface(MeshId mesh, Mat4 world, Vec3 color, f32 metallic, f32 roughness);
  // Queues `mesh` black but glowing with linear `color`, as a bulb.
  draw_glow(MeshId mesh, Mat4 world, Vec3 color);
  // Queues `mesh` placed by `world`, drawn with material `material` of
  // model `model`, as many meshes can share one model's materials, their
  // textures uploaded once.
  draw_material(MeshId mesh, ModelId model, num material, Mat4 world);
  // Queues every part of `model`, the model placed by `world`.
  draw_model(ModelId model, Mat4 world);
  // Queues `model` as `draw_model` does, as a plant standing at `world`'s
  // origin: leaning `give` metres a metre up before a wind of ten metres
  // a second, and only `share` of its leaves drawn, scattered over the
  // pixels, 1 all of them. Drawn with `share` and again, by another model
  // of it, with `share - 1`, the one dissolves into the other as `share`
  // falls from 1 to 0.
  draw_plant(ModelId model, Mat4 world, f32 share, f32 give);
  // Blows the wind `x` and `z` metres a second along each, `seconds`
  // since it rose.
  wind(f32 x, f32 z, f32 seconds);
  // Queues `model` posed by `count` skinning matrices, one a joint (what
  // `animation` works out), its shaped meshes blended toward its
  // `shape_count` shapes by the weights at `shapes`, placed by `world`. A
  // model with shapes and no joints is given none.
  draw_skinned(ModelId model, Mat4 world, Mat4* joints, num count, f32* shapes, num shape_count);

  // Queues a copy of virtual mesh `mesh` placed by `world` in plain sRGB
  // `color`.
  draw_virtual(VirtualId mesh, Mat4 world, Vec3 color);

  // Keeps at most `bytes` of virtual meshes' triangles loaded, those
  // the camera needs most; the coarsest are always kept.
  virtual_budget(num bytes);
  // Bytes of virtual meshes' triangles loaded now.
  virtual_loaded() num;
  // Turns leaving out what's hidden behind nearer things on or off; on to
  // begin with. Off only to compare: what's drawn looks the same.
  occlusion_culling(flag on);
  // Clusters of virtual meshes drawn in a recent frame, and drawn into
  // its shadows.
  drawn_clusters() num;
  shadow_clusters() num;
  // Meshes drawn last frame, and the draw calls they took.
  drawn_meshes() num;
  draw_calls() num;
}
```
