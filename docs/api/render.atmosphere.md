<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.atmosphere

Earth's atmosphere as light crosses it: air scattering blue light more
than red (Rayleigh), haze scattering all of it alike and forward (Mie),
and ozone taking some out, each thinning with height. What reaches the
ground from the sun is what the air along the way lets through, which is
why the sun reddens as it sets. Shaders draw the sky from the same
numbers (`shaders/include/atmosphere.glsl`); here, on the CPU, is what
the sun's own light needs, and where the sun is at a time of day.

## GROUND_KM

```fun
pub const f32 GROUND_KM       = 6360;
```

The ground's radius and the top of the air, in kilometres.

## TOP_KM

```fun
pub const f32 TOP_KM          = 6460;
```

## extinction_at

```fun
pub fun extinction_at(f32 km) Vec3
```

The light taken out per kilometre at `km` above the ground, for red,
green and blue.

## distance_to_top

```fun
pub fun distance_to_top(f32 km, f32 cos_zenith) f32
```

How far a ray from `km` above the ground, leaving at `cos_zenith` from
straight up, goes before it leaves the top of the air; 0 when it meets
the ground first.

## transmittance

```fun
pub fun transmittance(f32 km, f32 cos_zenith) Vec3
```

The share of red, green and blue light from the sun that reaches `km`
above the ground with the sun `cos_zenith` from straight up: 1 with no
air, less the thicker the air it crosses.

## sun_toward

```fun
pub fun sun_toward(f32 hour, num day, f32 latitude) Vec3
```

The way to the sun at `hour` (0 to 24, solar time) on day `day` of the
year (1 to 365), at `latitude` degrees north: x east, y up and z south.
Below the horizon at night.
