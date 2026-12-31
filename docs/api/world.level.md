<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# world.level

A scene's boxes in a physics world: each a body, still or one that can be
shoved, kept with what it takes to draw it, and room to read where each
is every frame. A solid prop stands in it as a still box no one sees,
and so does a city's ground, every pavement, building and tree trunk.

## Block

```fun
pub compound Block {
  BodyId body;
  Vec3   half;
  Vec3   color;
  f32    metallic;
  f32    roughness;
  flag   moves;
  flag   shown;
  flag   gone;
}
```

A box in the level: still, or a crate a player can shove, with its
surface; drawn, unless it's the box a prop stands in. One broken to
pieces is `gone`: its body has left the world.

## build_scene

```fun
pub fun build_scene(PhysicsEngine* p, Scene* scene, Vec<Block>* level)
```

Adds every box of `scene` to the world, and to `level` to draw, in the
scene's order, then a still box for each solid prop, then the city's
still boxes when it has one.

## city_bodies

```fun
pub fun city_bodies(Scene* scene, Vec<BodyDesc>* out)
```

The still boxes of `scene`'s city into `out`: its ground, pavements,
buildings and tree trunks; none without a city.

## city_room

```fun
pub fun city_room(Scene* scene) num
```

How many bodies `scene`'s city adds to a physics world, for opening one
with room for them, with room to grow should its edits add more.

## prop_bodies

```fun
pub fun prop_bodies(Scene* scene, Vec<BodyDesc>* out)
```

The still box each solid prop of `scene` stands in, its model's bounds
placed as the prop is. A prop whose model won't load has none.

## clear_level

```fun
pub fun clear_level(PhysicsEngine* p, Vec<Block>* level)
```

Takes every box of `level` out of the world, leaving it empty.

## Poses

```fun
pub compound Poses {
  BodyId* ids;
  Vec3*   positions;
  Quat*   rotations;
  num     count;
}
```

The level's bodies, and room to read where they are each frame.

### Poses.fill

```fun
pub fill(Vec<Block>* level)
```

Sizes the room to `level` and takes its bodies.

### Poses.read

```fun
pub read(PhysicsEngine* p)
```

Reads where every body is now.

### Poses.free

```fun
pub free()
```

## poses_new

```fun
pub fun poses_new() Poses
```
