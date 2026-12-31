<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# city.drivers

Cars driving lanes: each holds its own cruising speed, keeps a safe gap
behind the car ahead, brakes to a stop for people in its way and
pulls off again, turns its wheels by the ground they cover, and pitches
on its springs as it speeds up and brakes, nose dipping and lifting.

## WHEELS

```fun
pub const num WHEELS = 4;
```

## LaneCarLook

```fun
pub compound LaneCarLook {
  ModelId      body;
  ModelId      wheel;
  Vec3[WHEELS] corners;
  f32          radius;
}
```

What a car is drawn as: its body and one wheel, which is drawn at each
corner, its axle along x; the corners' places in the body's frame, front
left, front right, rear left, rear right; and the wheels' radius.

## Lane

```fun
pub compound Lane {
  Vec3 from;
  Vec3 to;
}
```

A straight lane from `from` to `to`, driven that way.

## LaneCar

```fun
pub compound LaneCar {
  num lane;
  f32 along;
  f32 speed;
  f32 cruise;
  // How far its wheels have turned, and its body's pitch and how fast
  // that's changing.
  f32 spin;
  f32 pitch;
  f32 pitch_rate;
}
```

## lane_car

```fun
pub fun lane_car(num lane, f32 along, f32 cruise) LaneCar
```

## drive

```fun
pub fun drive(Vec<LaneCar>* cars, Vec<Lane>* lanes, Vec<Vec3>* people, f32 dt)
```

Moves every car `dt` seconds on along `lanes`, minding `people`, each a
person's place.

## spring_pitch

```fun
pub fun spring_pitch(f32* pitch, f32* rate, f32 pull, f32 dt)
```

Moves a car body's `pitch` and how fast it's changing, `rate`, `dt`
seconds on its springs while it speeds up by `pull` metres a second
each second: braking dips the nose, pulling away lifts it.

## Stance

```fun
pub compound Stance {
  Vec3        at;
  Quat        turned;
  f32[WHEELS] lifts;
}
```

How a car stands on the ground: where, tipped with it, and how far each
wheel's moved up on its spring to stay on it.

### Stance.place

```fun
pub place(f32 pitch = 0) Mat4
```

Where its wheels are placed from, and with `pitch` its body, which
alone dips and lifts on its springs.

## stand_on

```fun
pub fun stand_on(LaneCarLook* look, Vec3 at, Vec3 facing, closure(Vec3) f32 ground) Stance
```

How a car drawn as `look` stands at `at` heading along `facing`, each
wheel on the ground, whose height straight down from a place `ground`
gives; or at `at`'s own height where that's nowhere near.

## draw_car

```fun
pub fun draw_car(SceneRenderer* r, LaneCarLook* look, LaneCar car, Vec<Lane>* lanes)
```

Queues car `car` through `r`: its body, and its wheels turned by the
ground covered, the right-hand pair turned round to face out.

## draw_car_at

```fun
pub fun draw_car_at(
  SceneRenderer* r,
  LaneCarLook*   look,
  Stance*        stands,
  f32            pitch,
  f32            covered
)
```

Queues a car drawn as `look` through `r`, standing as `stands`, its body
pitched on its springs and its wheels turned by the `covered` metres
it's driven.
