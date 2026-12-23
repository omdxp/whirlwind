<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.city

The `ww city` scene: a city two kilometres across grown from a seed, at
golden hour, the camera on a pavement by a crossing out among middling
buildings, looking down the street toward the towers. Its buildings rise in brick, plaster and
concrete, taller toward the middle, their windows glazed, over asphalt
and paved pavements, the sun turned so it rakes along the street. Cells
stream in round the camera; the rest stand as bare boxes. Needs
`scripts/fetch-assets.sh` run first.

## CityOptions

```fun
pub compound CityOptions {
  num frames;
  str shot;
  flag uncapped;
  flag profile;
  f32 hour;
  flag reference;
  u32 seed;
  num cars;
  num people;
  flag still;
}
```

How the scene runs: for `frames` frames, or until the window closes
when 0; `shot` saves the last frame; `uncapped` turns vsync off;
`profile` prints each render pass's time on the GPU; the sun where it
stands at `hour` on midsummer's day; `reference` path traces it;
`seed` grows the city; `cars` drive it and `people` walk it, held where
they are after a while when `still` is set, as the path tracer needs.

## city_options

```fun
pub fun city_options() CityOptions
```

## CityStats

```fun
pub compound CityStats {
  num frames;
  f64 seconds;
  str error;
}
```

What `run_city` reports back: frames drawn, or `NO_WINDOW` or
`NO_FEATURE` and why.

## run_city

```fun
pub fun run_city(CityOptions o) CityStats
```

Runs the scene as `o` says.
