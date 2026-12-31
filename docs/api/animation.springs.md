<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# animation.springs

Secondary motion: hair, tails and whatever else hangs from an animated
joint, following it by physics rather than by clips. Each joint named
with a chain's prefix whose parent is one too is a point mass, pulled
down by gravity and pushed by the wind, carried along by how it moved
last step, drawn back toward where the animation holds it, kept its
length from its parent and outside the spheres colliders put round the
body; the joints above are then turned to point at where their
children went, so the mesh bends with them.

## SpringCollider

```fun
pub compound SpringCollider {
  num  joint;
  Vec3 offset;
  f32  radius;
}
```

A sphere a joint carries, `offset` from it in its own frame, that
chains stay outside of.

## SpringSettings

```fun
pub compound SpringSettings {
  f32 stiffness;
  f32 damping;
  f32 gravity;
}
```

How chains move. `stiffness` is how much of the way back to its
animated place a point goes in a sixtieth of a second, 0 to 1;
`damping` how much of its speed it loses in that time; `gravity` in
metres a second squared, downward.

## spring_settings

```fun
pub fun spring_settings() SpringSettings
```

What suits hair: heavy enough to swing and settle, stiff enough to keep
its style.

## Springs

```fun
pub compound Springs {
  SpringSettings      settings;
  // The joints that are point masses, parents before children, each
  // with its rest distance from its parent, and where it is now and was
  // a step ago, in the world.
  Vec<num>            points;
  Vec<f32>            lengths;
  Vec<Vec3>           now;
  Vec<Vec3>           before;
  // The joints turned to follow them: each with a point mass among its
  // children, parents before children, and the child it points at.
  Vec<num>            benders;
  Vec<num>            aims;
  Vec<SpringCollider> colliders;
  flag                started;
}
```

### Springs.any

```fun
pub any() flag
```

Whether there's anything to move.

### Springs.collide

```fun
pub collide(Model* m, str joint, Vec3 offset, f32 radius)
```

Keeps chains outside a sphere of `radius` metres round joint `joint`,
`offset` from it in its own frame; a joint the model doesn't have
keeps nothing out.

### Springs.step

```fun
pub step(Model* m, Pose* pose, Mat4 place, f32 dt, Vec3 wind)
```

Moves the chains `dt` seconds on for the model placed by `place`,
posed by `pose`, in a wind blowing `wind` metres a second squared,
and turns `pose`'s joints above them to follow. The first step puts
every point where the animation holds it.

### Springs.free

```fun
pub free()
```

## springs_new

```fun
pub fun springs_new(Model* m, str prefix, SpringSettings settings) Springs
```

The chains of `m` whose joints are named starting `prefix`, as "hair"
finds `hair_0`, `hair_1` and so on, moving by `settings`. With no such
joints there's nothing to move, and `step` leaves poses as they are.
