<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.world

The `ww world` scene: lit 3D meshes with depth on Vulkan, a camera
circling a ring of cubes and spheres on a wide ground scattered with
thousands of rocks, and the 2D overlay drawn over it. A model, glTF or
cooked, can stand in the middle, and a scan in front of it, drawn
through virtualized geometry. What the camera and each shadow
cascade can't see is culled, and copies of a mesh are drawn together.
The camera circles until a movement key is pressed, then flies: WASD to
move, Q and E down and up, the arrows to turn, shift to hurry.

## WorldStats

```fun
pub compound WorldStats {
  // Frames drawn, or `NO_WINDOW` when no window or GPU could be had.
  num frames;
  f64 seconds;
  num objects;
  str error;
}
```

What `run_world` reports back.

## load_model

```fun
pub fun load_model(str path) Result<Model, Error>
```

The model at `path`: cooked when it ends in `.wwm`, glTF otherwise.

## WorldOptions

```fun
pub compound WorldOptions {
  num frames;
  flag uncapped;
  str shot;
  str model;
  str scan;
  num lights;
  flag profile;
  flag polished;
  f32 hour;
  f32 clouds;
  f32 rain;
  flag river;
  f32 aperture;
  f32 shutter;
  f32 iso;
  f32 focus;
  f32 focal;
  flag still;
  flag reference;
}
```

How the world runs: for `frames` frames, or until the window closes when
0; with the model at `model` in the middle when it isn't empty, the
scan at `scan` before it when that isn't, and `lights` point lights at
dusk. `uncapped` turns vsync off to measure; a
non-empty `shot` saves the last frame; `profile` prints each render
pass's average time on the GPU at the end; `polished` lays polished
steel for the ground, so it mirrors what stands on it; `hour`, 0 to 24,
draws the sky from the atmosphere with the sun where it stands then, or
-1 for the plain sky; `clouds`, 0 to 1, covers that much of the
atmosphere's sky with clouds the wind drifts; `rain`, 0 to 1, rains that
hard and wets the ground as much; `river` winds a river across the field;
`aperture`, an f-number, sees through a physical camera, focused
`focus` metres away, with `shutter` and `iso` setting its exposure, 0
for none; `focal`, millimetres, zooms the view to what a full-frame lens
that long sees, 0 for the usual wide view; `still` holds the camera
and everything in the world where they start; and `reference` path
traces the world, held still, rather than drawing it.

## world_options

```fun
pub fun world_options() WorldOptions
```

## run_world

```fun
pub fun run_world(WorldOptions o) WorldStats
```

Runs the world as `o` says.
