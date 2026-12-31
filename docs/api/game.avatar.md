<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.avatar

What a player is drawn as: the model its scene names, stood on its feet
at the origin and scaled to the height the scene gives, looking about
standing still and moving through its gaits as its speed rises; a plain
body moved by motion matching over the motion capture the scene names;
or, when the scene names neither, a plain box the size of its body.

## Avatar

```fun
pub compound Avatar {
  // Drawn as a box: no model, no clips.
  flag            boxed;
  MeshId          box;
  Vec3            box_size;
  Model*          model;
  ModelId         gpu;
  // From the model's own space to feet at the origin, its height tall.
  Mat4            stand;
  num             joints;
  // Moved by motion matching: every frame of the capture to match from,
  // shared by every player drawn this way; nil otherwise.
  MotionDatabase* motion;
}
```

### Avatar.mover

```fun
pub mover(ScenePlayer* player) Mover*
```

A mover for one player: motion matching over the capture, or its
model's idle clip standing still, blending through its gaits by
speed once it moves. Nil for a box, which has nothing to play.

### Avatar.skin_buffer

```fun
pub skin_buffer() Mat4*
```

Room for one player's skinning matrices.

### Avatar.draw

```fun
pub draw(SceneRenderer* r, Mover* a, Mat4* skin, Vec3 feet, f32 facing, Vec3 tint)
```

Draws the player posed as `a` says, feet at `feet`, turned `facing`
radians about up, in `tint` when it's a box. `skin` is scratch from
`skin_buffer`.

### Avatar.free

```fun
pub free(SceneRenderer* r)
```

## Mover

```fun
pub compound Mover {
  Animator*      clips;
  MotionMatcher* matched;
  Skeleton*      skeleton;
  Steering       steering;
}
```

How one player's body moves: through its model's clips by speed, or by
motion matching as it's steered. Nil for a box, which doesn't move.

### Mover.steer

```fun
pub steer(Vec3 velocity, Vec3 wanted, f32 facing)
```

How the player moves now and how it's asked to, in the world, and the
way it faces, round y from +z.

### Mover.update

```fun
pub update(f32 dt)
```

### Mover.state_name

```fun
pub state_name() str
```

What it's playing, in a word or two.

### Mover.skin

```fun
pub skin(Mat4* out)
```

The skinning matrices for the pose now.

### Mover.free

```fun
pub free()
```

## avatar_load

```fun
pub fun avatar_load(SceneRenderer* r, ScenePlayer* player, Avatar* out) str
```

Loads `player`'s model and uploads it through `r` into `out`, or makes
its box. Why it failed, or "".
