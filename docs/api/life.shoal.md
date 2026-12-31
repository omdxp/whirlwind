<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# life.shoal

Fish in running water: each holds a place in the stream, swimming into
the current just as hard as it pushes, drifts off and comes back, keeps
clear of the others, the bed and the surface, and now and then darts
away. Its body bends in a wave from head to tail, faster the harder it
swims.

## Fish

```fun
pub compound Fish {
  Vec3 at;
  // How it moves over the ground, and through the water, which is the way
  // it faces.
  Vec3 going;
  Vec3 swims;
  Vec3 facing;
  // The place it holds, and how long it is.
  Vec3 home;
  f32  length;
  // How far through a beat of its tail it is, 0 to 1, how wide it beats,
  // and how far it's bent to turn, in radians along its whole length.
  f32  beat;
  f32  effort;
  f32  bend;
  // Seconds until it next darts, and how long it still does.
  f32  rest;
  f32  dart;
}
```

## Shoal

```fun
pub compound Shoal {
  Vec<Fish> fish;
  f32       time;
  u32       noise;
}
```

### Shoal.add

```fun
pub add(Vec3 home, f32 length)
```

A fish `length` metres long, about `home`.

### Shoal.step

```fun
pub step(f32 dt, Vec3 current, f32 level, closure(Vec3) f32 floor)
```

Swims them all `dt` seconds on through water running at `current`,
whose surface stands at `level` over the bed `floor` gives.

### Shoal.place

```fun
pub place(num i, FishSpine* spine) Mat4
```

Where fish `i` is and the way it faces.

### Shoal.bend

```fun
pub bend(num i, FishSpine* spine, Mat4* out)
```

The skinning matrices of fish `i` as it's bent now, into `out`, one
for each of the model's joints.

### Shoal.draw

```fun
pub draw(SceneRenderer* r, ModelId model, FishSpine* spine)
```

Queues every fish as `model` through `r`.

### Shoal.free

```fun
pub free()
```

## FishSpine

```fun
pub compound FishSpine {
  num             count;
  Vec3[MAX_SPINE] rest;
  num[MAX_SPINE]  joint;
  num             joints;
  f32             length;
}
```

Where a model's spine is bent: its joints from head to tail and where
each stands when it's straight, along +z from the tail.

## shoal_new

```fun
pub fun shoal_new(u32 seed) Shoal
```

No fish yet, what they do varied by `seed`.

## fish_spine

```fun
pub fun fish_spine(Model* m, f32 length) FishSpine
```

The spine of `m`, a fish `length` metres long whose joints are named
"spine_0" at its head and on toward its tail.
