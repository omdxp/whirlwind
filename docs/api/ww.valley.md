<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.valley

The `ww valley` scene: a small town and a ranch in a valley at golden
hour, walked by people whose hair swings as they go. Needs
`scripts/fetch-assets.sh` run first.

## HAZE

```fun
pub const f32 HAZE = 0.0006;
```

The haze over the valley: the share of light it stops each metre at the
river's height, and how fast it thins going up, per metre.

## ValleyStop

```fun
pub compound ValleyStop {
  flag framed;
  Vec3 eye;
  Vec3 at;
  f32 hour;
  f32 moment;
}
```

One of several places a single run is seen from in turn: `eye` looking at
`at` when `framed`, else the trailer `moment` seconds in.

## ValleyOptions

```fun
pub compound ValleyOptions {
  num frames;
  str shot;
  flag uncapped;
  flag profile;
  f32 hour;
  flag framed;
  Vec3 eye;
  Vec3 at;
  // The walker the camera keeps beside, or -1.
  num follow;
  // How much of the sky is cloud, 0 to 1.
  f32 clouds;
  // How hard it rains, 0 to 1, and how wet it's left everything.
  f32 rain;
  f32 wet;
  // How thick the haze is at the river, the share of light it stops each
  // metre.
  f32 haze;
  // Seconds into the trailer to start.
  f32 moment;
  // Which of the trailer's scores plays, by what's after `score_` in its
  // file's name; the band's when "".
  str score;
  // The season where the camera's held or flown by hand.
  Season season;
  // The places to see it from, each for `frames` frames, the last of them
  // saved beside `shot` under the stop's number; none for one run as the
  // rest says.
  Vec<ValleyStop> stops;
}
```

How the scene runs: for `frames` frames, or until the window closes
when 0; `shot` saves the last frame; `uncapped` turns vsync off;
`profile` prints each render pass's time on the GPU; the sun where it
stands at `hour` on midsummer's day; and, when `framed`, the camera at
`eye` looking at `at` rather than flying the valley.

## season_named

```fun
pub fun season_named(str name) Season
```

The season called `name`, at its height; summer for any other.

## valley_stops

```fun
pub fun valley_stops(str moments, str eyes, str ats, str hours) Vec<ValleyStop>
```

The stops `moments`, or `eyes` and `ats` with `hours`, give: each a list
parted by semicolons, moments by commas, the last hour standing for any
missing.

## valley_options

```fun
pub fun valley_options() ValleyOptions
```

## ValleyStats

```fun
pub compound ValleyStats {
  num frames;
  f64 seconds;
  str error;
}
```

What `run_valley` reports back: frames drawn, or `NO_WINDOW` and why.

## parse_vec3

```fun
pub fun parse_vec3(str text) Vec3
```

A point written "x,y,z", missing parts 0.

## run_valley

```fun
pub fun run_valley(ValleyOptions o) ValleyStats
```
