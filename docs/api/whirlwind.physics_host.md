<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.physics_host

The physics engine this build uses. Scenes hold a `PhysicsEngine*` and
call it directly: the engine is chosen here, at build time, so stepping
and reading thousands of bodies pays no dispatch through the `Physics`
shape. Each engine still implements that shape, so the compiler checks
it keeps the contract, and changing engines is changing this alias.

## PhysicsEngine

```fun
pub als PhysicsEngine = JoltPhysics;
```

## physics_open

```fun
pub fun physics_open(PhysicsEngine* out, num max_bodies) str
```

Opens a world of up to `max_bodies` bodies in `out`. Returns why it
failed, or "".

## physics_close

```fun
pub fun physics_close(PhysicsEngine* world)
```

Takes every body out and closes the world.
