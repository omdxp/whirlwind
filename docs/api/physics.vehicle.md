<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# physics.vehicle

A car on the physics port: a box of a body riding on four wheels, each
a ray cast down from under the body. Where a wheel meets the ground a
spring and damper hold the body up, and its tyre pushes along it, the
engine driving the front wheels and the brakes on all four, and grips
across it so the car turns rather than slides, never more than the load
on the tyre allows. The car is stepped before the world is, and works
on any physics engine behind the port.

## VehicleDesc

```fun
pub compound VehicleDesc {
  Vec3 half;
  f32  mass;
  f32  wheel_radius;
  f32  axle;
  f32  track;
  f32  rest;
  f32  bounce;
  f32  drive;
  f32  brake;
  f32  max_steer;
  f32  grip;
  f32  top_speed;
}
```

How a car is built and drives. `half` is half its body each way, facing
+x with y up; its wheels are `wheel_radius`, `axle` ahead of and behind
its middle and `track` either side, hung `rest` below the body on
springs that bounce `bounce` times a second, half damped. The engine
pushes the car with `drive` newtons up to `top_speed` metres a second,
the brakes slow it with `brake`; the front wheels steer `max_steer`
radians at a standstill, less at speed; a tyre grips with `grip` times
its load.

## vehicle_desc

```fun
pub fun vehicle_desc() VehicleDesc
```

A family car: 4.4 by 1.8 metres, 1,300 kilograms, about 50 metres a
second flat out.

## Vehicle

```fun
pub compound Vehicle {
  BodyId      body;
  VehicleDesc desc;
  f32         steer;
  f32[4]      rolled;
  f32[4]      reach;
  flag[4]     grounded;
}
```

A car in the world: its body, how it's built, where its wheels are
steered and how far they've rolled, and, for each, how far its spring
reaches below the body and whether it touches the ground.

### Vehicle.forward

```fun
pub forward(PhysicsEngine* p) Vec3
```

The way the car faces, flat on the ground or not.

### Vehicle.speed

```fun
pub speed(PhysicsEngine* p) f32
```

How fast it goes along the way it faces, backward below zero.

### Vehicle.step

```fun
pub step(PhysicsEngine* p, f32 forward, f32 right, f32 hand_brake, f32 dt)
```

Drives the car `dt` seconds' worth before the world steps: `forward`
from -1 to 1 on the accelerator, pressing back braking until it stops
and then reversing; `right` from -1 to 1 on the wheel; `hand_brake`
from 0 to 1 locks the rear wheels.

### Vehicle.wheel_place

```fun
pub wheel_place(PhysicsEngine* p, num k) Mat4
```

Where wheel `k` is, steered and rolled, for drawing a wheel standing
along x with its axle along z.

### Vehicle.wheel_at

```fun
pub wheel_at(Vec3 at, Quat turn, num k) Mat4
```

Where wheel `k` is with the body at `at` turned `turn`: for a car
drawn where another program moves it.

### Vehicle.state

```fun
pub state(PhysicsEngine* p) VehicleState
```

Everything that moves it, to send another program or go back to.

### Vehicle.restore

```fun
pub restore(PhysicsEngine* p, VehicleState s)
```

Puts it back as `s` says, at once.

### Vehicle.remove

```fun
pub remove(PhysicsEngine* p)
```

Takes the car out of the world.

## CAR_REACH

```fun
pub const f32 CAR_REACH = 5;
```

How near a car a player must stand to get in, in metres.

## VehicleState

```fun
pub compound VehicleState {
  Vec3   at;
  Quat   turn;
  Vec3   velocity;
  Vec3   spin;
  f32    steer;
  f32[4] rolled;
  f32[4] reach;
}
```

A car's state: where its body is, how it's turned, moving and spinning,
how far the wheel is turned, and each wheel's roll and reach.

## vehicle_new

```fun
pub fun vehicle_new(PhysicsEngine* p, VehicleDesc d, Vec3 at, f32 yaw) Vehicle
```

A car built as `d` in `p`'s world at `at`, facing `yaw` radians round from +x
toward -z.
