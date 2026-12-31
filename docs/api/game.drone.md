<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.drone

A drone flown by hand: it goes where it's sent the way four rotors would
take it, gathering speed and sliding to a stop, leaning into both, and
hangs still when it's sent nowhere. Its camera is on a gimbal, turned by
itself, and it bumps off what's solid.

## DroneInput

```fun
pub compound DroneInput {
  f32  forward;
  f32  right;
  f32  up;
  f32  turn;
  f32  tilt;
  flag fast;
}
```

What a frame's input asks of it: which way to go, each -1 to 1, and how
far to turn the camera, in radians.

## Drone

```fun
pub compound Drone {
  Vec3 at;
  // Metres a second.
  Vec3 velocity;
  // Which way its camera's turned to look and which way it does yet: yaw
  // 0 faces -z, growing toward +x, and pitch 0 is level.
  f32  yaw;
  f32  pitch;
  f32  looks_yaw;
  f32  looks_pitch;
  // How far the picture leans.
  f32  roll;
  // Its speed along the ground, and with `fast` asked for.
  f32  speed;
  f32  fast_speed;
  // How quickly it takes up the speed it's asked for, a second.
  f32  grip;
  // How big it is, from its middle.
  f32  radius;
  // How hard its rotors work, 1 hanging still.
  f32  power;
  // How hard it last hit something, 0 to 1, dying away.
  f32  hit;
  // How much of its leaning, hanging and being knocked its camera shows,
  // from 0, held level and still.
  f32  shakes;
  // The seconds it's flown.
  f32  flown;
}
```

### Drone.camera

```fun
pub camera() Cam3D
```

Its camera.

### Drone.step

```fun
pub step(
  DroneInput            input,
  f32                   dt,
  Solids*               solids,
  Movers*               movers,
  closure(f32, f32) f32 ground
)
```

Flies it `dt` seconds by `input`, clear of what's in `solids` and what
moves in `movers`, and over the ground, whose height `ground` gives at
an x and z.

## drone_new

```fun
pub fun drone_new(Vec3 at, f32 yaw, f32 pitch) Drone
```

A drone at `at`, its camera facing `yaw` and `pitch`.
