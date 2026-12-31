<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# physics.destruction

Things that break: a scene's breakable boxes, each cut into its pieces
as the level is built, standing whole until something hits it faster
than its strength. Then it leaves the world and its pieces take its
place, each its own body moving as the whole was, pushed away from where
it was hit; a piece hitting another breakable can break that too. Debris
costs only where someone is: once a breakage's pieces have all come to
rest far from every viewer, they go, and past a set amount, the oldest
breakage's go too.

## MAX_DEBRIS

```fun
pub const num MAX_DEBRIS  = 512;
```

How many pieces may be in the world at once.

## DEBRIS_KEPT

```fun
pub const f32 DEBRIS_KEPT = 100;
```

How far from every viewer resting pieces are let go, in metres.

## Breakable

```fun
pub compound Breakable {
  num         block;
  f32         strength;
  Vec<Piece>  pieces;
  flag        broken;
  num         broke_at;
  Vec<BodyId> bodies;
}
```

One breakable box: which block of the level it is, its pieces in its own
frame, whether it has broken, and when it did, by breakages so far; and
once broken, each piece's body.

## Breakables

```fun
pub compound Breakables {
  Vec<Breakable> items;
  Vec<Hit>       hits;
  // Breakages so far, and pieces in the world now.
  num            broken;
  num            debris;
}
```

### Breakables.update

```fun
pub update(PhysicsEngine* p, Scene* scene, Vec<Block>* level) num
```

Breaks whatever the world's latest hits broke. How many broke.

### Breakables.update_where

```fun
pub update_where(PhysicsEngine* p, Scene* scene, Vec<Block>* level, Vec<flag>* moved_here) num
```

As `update`, breaking only what may break here: what never moves, and
of what moves, what `moved_here` says this world moves, by block; nil
for everything.

### Breakables.broke_elsewhere

```fun
pub broke_elsewhere(PhysicsEngine* p, Vec<Block>* level, num i)
```

Takes breakable `i`'s whole body out of the world without pieces of
its own: it broke in another world, which moves its pieces.

### Breakables.break_apart

```fun
pub break_apart(PhysicsEngine* p, Scene* scene, Vec<Block>* level, num i, Hit h)
```

Breaks item `i` apart where hit `h` struck it.

### Breakables.settle

```fun
pub settle(PhysicsEngine* p, Vec<Vec3>* viewers)
```

Lets go of every breakage whose pieces all rest farther than
`DEBRIS_KEPT` from each of `viewers`.

### Breakables.free

```fun
pub free(PhysicsEngine* p)
```

Takes every piece out of `p`'s world and lets go of the pieces.

## breakables

```fun
pub fun breakables(Scene* scene) Breakables
```

The breakable boxes of `scene`, built as `level` in the scene's order,
cut into their pieces; the same pieces in every program.
