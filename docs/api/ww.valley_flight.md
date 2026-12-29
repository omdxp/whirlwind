<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.valley_flight

The valley's trailer, flown in one take: out of the clouds, along the
river, over the town as a storm comes in, into the river under the rain,
through a night down there, and out into the next day's evening for the
title. The camera goes from waypoint to waypoint on one smooth course,
leaning into its turns, while the hour and the weather go their own way.
The times are the music's: it turns every `TURN` seconds.

## TURN

```fun
pub const f32 TURN = 27.586;
```

The music's turn, sixteen bars, in seconds.

## STORM_AT

```fun
pub const f32 STORM_AT = 55.17;
```

When the band stops for the storm; the camera goes into the river; it
breaks out again as the band comes back; and the band stops for good.

## PLUNGE_AT

```fun
pub const f32 PLUNGE_AT = 82.76;
```

## BURST_AT

```fun
pub const f32 BURST_AT = 96.55;
```

## STILL_AT

```fun
pub const f32 STILL_AT = 124.14;
```

## FLIGHT_LONG

```fun
pub const f32 FLIGHT_LONG = 132;
```

How long it is, what the music's as long as.

## THUNDERS

```fun
pub const num THUNDERS = 3;
```

When thunder's heard, how loud, and which of its recordings; what's
near lights the valley first.

## THUNDER_AT

```fun
pub const f32[THUNDERS] THUNDER_AT = [53.2, 61.2, 80];
```

## THUNDER_LOUD

```fun
pub const f32[THUNDERS] THUNDER_LOUD = [0.5, 0.95, 0.85];
```

## FlightPose

```fun
pub compound FlightPose {
  Vec3 eye;
  // The way it looks, of length 1, and how far it leans, in radians.
  Vec3 way;
  f32 roll;
  f32 fov;
  // Metres a second it's going.
  f32 speed;
  f32 hour;
  f32 gloom;
  f32 clouds;
  f32 rain;
  f32 wet;
  f32 cool;
  Season season;
}
```

Where the camera is in a moment of the flight, and what it's in.

## Flight

```fun
pub compound Flight {
  Vec<Waypoint> course;
  Vec<Sky> skies;
  Vec<YearMark> year;
}
```

### Flight.free

```fun
pub free()
```

### Flight.eye

```fun
pub eye(f32 t) Vec3
```

Where the camera is `t` seconds in.

### Flight.way

```fun
pub way(f32 t) Vec3
```

The way the camera looks `t` seconds in, of length 1.

### Flight.pose

```fun
pub pose(f32 t) FlightPose
```

All there is to know of the flight `t` seconds in.

## season_between

```fun
pub fun season_between(Season a, Season b, f32 u) Season
```

The season a share `u` of the way from `a` to `b`.

## flight

```fun
pub fun flight() Flight
```

## lightning

```fun
pub fun lightning(f32 t) f32
```

How bright lightning is `t` seconds in, from 0 to 1: a flash and a
weaker one after it, before thunder that's near.
