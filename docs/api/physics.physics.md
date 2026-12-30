<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# physics.physics

What game code simulates rigid bodies through, whichever engine runs
underneath: `JoltPhysics` on Jolt Physics today. Each engine implements
this shape, so the compiler holds it to the contract; physics_host picks
one at build time, so scenes call it directly rather than through the
shape, and swapping engines, Whirlwind's own included, is one line.

Units are meters, seconds and kilograms, y up.

## BodyId

```fun
pub compound BodyId {
  u32 id;
}
```

A body as the engine that made it knows it. Only meaningful to that
engine.

## Motion

```fun
pub enum Motion {
  Static,
  Kinematic,
  Dynamic,
}
```

How a body moves: never, only where it's put, or under forces.

## Heights

```fun
pub compound Heights {
  num  samples;
  f32  spacing;
  f32* values;
}
```

Ground as a square grid of heights: `samples` by `samples` of them,
`spacing` apart, row after row going +z, each row going +x.

## Collider

```fun
pub enum Collider {
  // Half its size along each axis.
  Box(Vec3),
  // Its radius.
  Sphere(f32),
  // Half the length of its straight middle, standing along y, and its
  // radius.
  Capsule(f32, f32),
  // Ground, which never moves: only for a static body. The heights are
  // copied, so they can be freed once the body is added.
  Heightfield(Heights*),
  // The smallest convex shape around the points at the first, as many as
  // the second says, about the body's position: a broken piece of
  // something. The points are copied, so they can be freed once the body
  // is added.
  Hull(Vec3*, num),
}
```

A body's shape, centered on its position, but for a heightfield, whose
first height is at its position.

## BodyDesc

```fun
pub compound BodyDesc {
  Collider collider;
  Vec3     position;
  Quat     rotation;
  Motion   motion;
  // Velocity it starts with.
  Vec3     velocity;
  // From 0 (ice) up; 0.5 is wood on wood.
  f32      friction;
  // From 0 (no bounce) to 1 (bounces back as fast as it hit).
  f32      restitution;
  // In kilograms; 0 works it out from the collider as if it were water.
  f32      mass;
}
```

What to make a body from.

## body_desc

```fun
pub fun body_desc(Collider collider, Vec3 position, Motion motion) BodyDesc
```

A body of `collider` at `position`, upright and still, with everyday
friction and no bounce.

## CharacterId

```fun
pub compound CharacterId {
  u32 id;
}
```

A character the engine moves: an upright capsule that walks rather than
tumbles. It slides along walls, climbs steps and stays on the ground
going down slopes, but falls only as the velocity it's given says;
gravity and jumping are the game's to decide.

## CharacterDesc

```fun
pub compound CharacterDesc {
  // Where its feet are.
  Vec3 position;
  // From its feet to the top of its head, and its girth's radius.
  f32  height;
  f32  radius;
  // The steepest ground it can stand on, in radians.
  f32  max_slope;
  // The highest step it walks up without jumping.
  f32  step_height;
  // Its weight, in kilograms, and the most force it pushes what it walks
  // into with, in newtons.
  f32  mass;
  f32  strength;
}
```

## character_desc

```fun
pub fun character_desc(Vec3 position) CharacterDesc
```

A person-sized character standing at `position`: 1.8 m tall, 0.3 m in
radius, 70 kg, walking up 50 degree slopes and 0.4 m steps and shoving
with up to 600 N.

## RayHit

```fun
pub compound RayHit {
  flag   hit;
  BodyId body;
  Vec3   point;
  // How far along the ray it hit, from 0 at its start to 1 at its end.
  f32    fraction;
}
```

Where a ray first met a body. `hit` is false when it met none.

## Hit

```fun
pub compound Hit {
  BodyId a;
  BodyId b;
  Vec3   point;
  Vec3   normal;
  f32    speed;
}
```

Two bodies meeting hard enough to note: which, where, the way from the
first toward the second, and how fast they closed along it, in metres
a second.

## HIT_SPEED

```fun
pub const f32 HIT_SPEED = 1;
```

How fast two bodies must close for their meeting to be a hit, in metres
a second: slower is resting, rolling or a nudge.

## Physics

```fun
pub shape Physics {
  // Adds a body and returns it.
  add(BodyDesc desc) BodyId;
  // Takes a body out of the world.
  remove(BodyId body);
  // Moves the world `dt` seconds on.
  step(f32 dt);

  position(BodyId body) Vec3;
  rotation(BodyId body) Quat;
  velocity(BodyId body) Vec3;
  set_velocity(BodyId body, Vec3 velocity);
  // How fast it turns: about the axis it points along, at its length in
  // radians a second.
  spin(BodyId body) Vec3;
  set_spin(BodyId body, Vec3 spin);
  // Changes a dynamic body's momentum at once, as a hit would.
  impulse(BodyId body, Vec3 impulse);
  // The same, the hit landing at `point`, so it turns the body too.
  impulse_at(BodyId body, Vec3 impulse, Vec3 point);
  // How fast the point of a body at `point` moves, its spin included.
  point_velocity(BodyId body, Vec3 point) Vec3;
  // Moves a kinematic body so it reaches `position` and `rotation` after
  // `dt` seconds, pushing what's in its way.
  move_kinematic(BodyId body, Vec3 position, Quat rotation, f32 dt);
  // Puts a body at `position` turned `rotation` at once, through nothing
  // in between and pushing nothing aside.
  teleport(BodyId body, Vec3 position, Quat rotation);
  // False once a body has come to rest; a resting body costs nothing to
  // step until something touches it.
  awake(BodyId body) flag;
  // How many bodies are awake.
  awake_count() num;
  // Every one of `count` bodies' position and rotation at once, the way a
  // frame reads them to draw.
  poses(BodyId* bodies, num count, Vec3* positions, Quat* rotations);

  add_character(CharacterDesc desc) CharacterId;
  remove_character(CharacterId character);
  // Moves a character `dt` seconds at `velocity`, as far as the world lets
  // it: blocked by walls, up steps, and kept on the ground going down.
  move_character(CharacterId character, Vec3 velocity, f32 dt);
  // Where its feet are.
  character_position(CharacterId character) Vec3;
  // Puts its feet at `position` at once, through nothing in between, as
  // a correction from an authoritative copy of the world does.
  set_character_position(CharacterId character, Vec3 position);
  // The velocity it actually moved at, after what stopped it.
  character_velocity(CharacterId character) Vec3;
  // True while it stands on ground it can walk on.
  character_grounded(CharacterId character) flag;

  // The hits since the world last stepped and this was last asked, into
  // `out`, emptied first: each pair of bodies once, when they start to
  // touch.
  hits(Vec<Hit>* out);
  // The first body along the segment from `from` to `from + along`.
  raycast(Vec3 from, Vec3 along) RayHit;
  set_gravity(Vec3 gravity);
  // How many bodies the world holds.
  count() num;
  // The engine's name, for logs.
  name() str;
}
```
