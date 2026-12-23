<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.ocean

The `ww ocean` scene: open sea to the horizon under the atmosphere's
sky, its waves raised by the wind, a few rocks standing out of it, and
the camera circling low over the water. WASD and the arrows fly the
camera once a key is pressed, as in the world.

## OceanOptions

```fun
pub compound OceanOptions {
  num frames;
  str shot;
  flag uncapped;
  flag profile;
  f32 hour;
  f32 clouds;
  f32 wind;
  flag still;
  flag reference;
}
```

How the sea runs: for `frames` frames, or until the window closes when
0; `shot` saves the last frame; `uncapped` turns vsync off; `profile`
prints each render pass's time on the GPU; the sun where it stands at
`hour` on midsummer's day; `clouds` of the sky covered; the wind
blowing `wind` metres a second; `still` holds the camera and the waves
where they start; and `reference` path traces the sea, held still.

## ocean_options

```fun
pub fun ocean_options() OceanOptions
```

## OceanStats

```fun
pub compound OceanStats {
  num frames;
  f64 seconds;
  str error;
}
```

What `run_ocean` reports back: frames drawn, or `NO_WINDOW` or
`NO_FEATURE` and why.

## run_ocean

```fun
pub fun run_ocean(OceanOptions o) OceanStats
```

Runs the sea as `o` says.
