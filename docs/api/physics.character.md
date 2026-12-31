<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# physics.character

A walking character for game code: the way to walk and whether to jump
in, a character moved through the physics engine out. Gravity, jumping
and how quickly it gets up to speed live here, the same whichever
engine runs underneath.

## Walker

```fun
pub compound Walker {
  CharacterId body;
  // Its velocity after the last step, falling included.
  Vec3        velocity;
  // How fast it walks, in meters a second.
  f32         speed;
  // How fast it leaves the ground when it jumps.
  f32         jump_speed;
  f32         gravity;
  // How quickly it reaches the speed it's asked for: higher is snappier.
  f32         grip;
}
```

### Walker.step

```fun
pub step(PhysicsEngine* p, Vec3 wish, flag jump, f32 dt)
```

Walks `dt` seconds toward `wish`, a direction on the ground no longer
than 1 (shorter walks slower), jumping if `jump` and standing.

### Walker.position

```fun
pub position(PhysicsEngine* p) Vec3
```

Where its feet are.

### Walker.reset

```fun
pub reset(PhysicsEngine* p, Vec3 at, Vec3 velocity)
```

Puts it at `at` moving at `velocity` at once, as when the server
corrects where a predicted player is.

### Walker.grounded

```fun
pub grounded(PhysicsEngine* p) flag
```

## walker_new

```fun
pub fun walker_new(PhysicsEngine* p, Vec3 at) Walker
```

A walker standing at `at`, person-sized, walking at 4.5 m/s and jumping
about a meter high.

## walker_with

```fun
pub fun walker_with(PhysicsEngine* p, CharacterDesc desc) Walker
```

A walker with the body `desc` describes, walking and jumping as
`walker_new`'s does.
