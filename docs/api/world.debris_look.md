<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# world.debris_look

A level's breakables as they're drawn: a mesh for each piece uploaded
once, the pieces drawn where physics has them in a game played alone,
or where the servers sent them played together. A broken box is no
longer drawn whole: the caller asks which.

## DebrisLook

```fun
pub compound DebrisLook {
  SceneRenderer* r;
  // The breakables, broken in this program's own world when played
  // alone, and a mesh for each of their pieces, in order.
  Breakables     breaks;
  Vec<MeshId>    meshes;
  Vec<flag>      uploaded;
}
```

### DebrisLook.item_of

```fun
pub item_of(num box) num
```

Which breakable box `box` of the scene is, by its place among them,
or -1 for one that doesn't break.

### DebrisLook.draw

```fun
pub draw(Scene* s, PhysicsEngine* p)
```

Draws the pieces of what broke in `p`'s world.

### DebrisLook.draw_shared

```fun
pub draw_shared(Scene* s, GameClient* c)
```

Draws the pieces of what broke as the servers `c` hears from sent
them.

### DebrisLook.free

```fun
pub free(PhysicsEngine* p)
```

Takes any pieces out of `p`'s world and lets go of the meshes.

## debris_look

```fun
pub fun debris_look(SceneRenderer* r, Scene* s) DebrisLook
```

The breakables of `s`, their pieces' meshes uploaded through `r`.
