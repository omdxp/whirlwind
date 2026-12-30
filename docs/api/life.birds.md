<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# life.birds

Birds flocking over a place: each keeps clear of the birds nearest it,
flies the way they fly and holds to the flock, while the flock wheels
round where it roosts, wandering as it goes; wings beat in bursts with
glides between, each bird to its own time.

## Bird

```fun
pub compound Bird {
  Vec3 at;
  Vec3 going;
  // How far through a wingbeat it is, seconds left of its glide, and how
  // much of its stroke its wings make, easing between the two.
  f32  beat;
  f32  glide;
  f32  stroke;
  // How far it leans into its turn, in radians.
  f32  bank;
  // How far off the flock's height it flies, and how fast for a bird of it.
  f32  above;
  f32  pace;
}
```

## Flock

```fun
pub compound Flock {
  Vec<Bird> birds;
  // Where it roosts, how far round it wheels and how high.
  Vec3      home;
  f32       reach;
  f32       height;
  f32       time;
  // Whether it's flown yet.
  flag      up;
  u32       noise;
}
```

### Flock.step

```fun
pub step(f32 dt, Vec3 watched, closure(Vec3) f32 ground)
```

Flies the flock `dt` seconds on, clear of what watches it from
`watched` and of the ground, whose height at a place `ground` says.

### Flock.draw

```fun
pub draw(SceneRenderer* r, MeshId body, MeshId wing, Vec3 colour)
```

Queues every bird through `r`: its body, and its wings at their beat.

### Flock.bird_at

```fun
pub bird_at(num pick) Vec3
```

Where one of its birds is, picked by `pick`, for its call.

### Flock.free

```fun
pub free()
```

## flock_new

```fun
pub fun flock_new(Vec3 home, f32 reach, f32 height, num count, u32 seed) Flock
```

A flock of `count` birds over `home`, wheeling `reach` metres round it
`height` metres up, varied by `seed`.

## bird_body

```fun
pub fun bird_body() MeshData
```

A bird's body along +z, as a crow's is: a strong beak, the head, a deep
breast drawn out to the tail, and the tail's fan.

## bird_wing

```fun
pub fun bird_wing() MeshData
```

One wing, out along +x from the body: arched, broad to its wrist, and
parted into feathers at its tip.
