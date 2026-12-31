<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# physics.physics_jolt

`Physics` on Jolt Physics, through joltc loaded while the program runs.
scripts/fetch-jolt.sh builds the library into vendor/joltc.

## JoltPhysics

```fun
pub compound JoltPhysics {
  Jolt*                         jolt;
  JPH_JobSystem*                jobs;
  // Scratch memory for stepping this world: Jolt's own is shared by the
  // whole program and is not safe to use from two threads at once.
  JPH_TempAllocator*            scratch;
  JPH_ObjectLayerPairFilter*    pairs;
  JPH_BroadPhaseLayerInterface* broad;
  JPH_ObjectVsBroadPhaseLayerFilter* broad_pairs;
  JPH_PhysicsSystem*            system;
  JPH_BodyInterface*            bodies;
  JPH_NarrowPhaseQuery*         query;
  // What `CharacterId`s index, nil once removed.
  Vec<JoltCharacter>            characters;
  // The hits Jolt reports as it steps, from its own threads.
  JPH_ContactListener*          listener;
  JoltHits*                     hits;
}
```

### JoltPhysics.add

```fun
pub add(BodyDesc desc) BodyId
```

### JoltPhysics.remove

```fun
pub remove(BodyId body)
```

### JoltPhysics.hits

```fun
pub hits(Vec<Hit>* out)
```

### JoltPhysics.step

```fun
pub step(f32 dt)
```

### JoltPhysics.position

```fun
pub position(BodyId body) Vec3
```

### JoltPhysics.rotation

```fun
pub rotation(BodyId body) Quat
```

### JoltPhysics.velocity

```fun
pub velocity(BodyId body) Vec3
```

### JoltPhysics.set_velocity

```fun
pub set_velocity(BodyId body, Vec3 velocity)
```

### JoltPhysics.spin

```fun
pub spin(BodyId body) Vec3
```

### JoltPhysics.set_spin

```fun
pub set_spin(BodyId body, Vec3 spin)
```

### JoltPhysics.impulse

```fun
pub impulse(BodyId body, Vec3 impulse)
```

### JoltPhysics.impulse_at

```fun
pub impulse_at(BodyId body, Vec3 impulse, Vec3 point)
```

### JoltPhysics.point_velocity

```fun
pub point_velocity(BodyId body, Vec3 point) Vec3
```

### JoltPhysics.move_kinematic

```fun
pub move_kinematic(BodyId body, Vec3 position, Quat rotation, f32 dt)
```

### JoltPhysics.teleport

```fun
pub teleport(BodyId body, Vec3 position, Quat rotation)
```

### JoltPhysics.awake

```fun
pub awake(BodyId body) flag
```

### JoltPhysics.awake_count

```fun
pub awake_count() num
```

### JoltPhysics.poses

```fun
pub poses(BodyId* bodies, num count, Vec3* positions, Quat* rotations)
```

### JoltPhysics.add_character

```fun
pub add_character(CharacterDesc desc) CharacterId
```

### JoltPhysics.remove_character

```fun
pub remove_character(CharacterId character)
```

### JoltPhysics.move_character

```fun
pub move_character(CharacterId character, Vec3 velocity, f32 dt)
```

### JoltPhysics.set_character_position

```fun
pub set_character_position(CharacterId character, Vec3 position)
```

### JoltPhysics.character_position

```fun
pub character_position(CharacterId character) Vec3
```

### JoltPhysics.character_velocity

```fun
pub character_velocity(CharacterId character) Vec3
```

### JoltPhysics.character_grounded

```fun
pub character_grounded(CharacterId character) flag
```

### JoltPhysics.raycast

```fun
pub raycast(Vec3 from, Vec3 along) RayHit
```

### JoltPhysics.set_gravity

```fun
pub set_gravity(Vec3 gravity)
```

### JoltPhysics.count

```fun
pub count() num
```

### JoltPhysics.name

```fun
pub name() str
```

## jolt_library

```fun
pub fun jolt_library() str
```

Where joltc is, from the engine's own directory.

## jolt_physics_open

```fun
pub fun jolt_physics_open(JoltPhysics* out, num max_bodies) str
```

Opens a world on Jolt in `out` holding up to `max_bodies` bodies.
Returns why it failed, or "".

## jolt_physics_close

```fun
pub fun jolt_physics_close(JoltPhysics* p)
```

Takes every body out and closes the world. Jolt itself stays up for the
next one.
