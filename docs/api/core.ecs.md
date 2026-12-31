<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# core.ecs

Entities and components. An `Entity` is an index plus a generation, so a
handle to a despawned entity never reaches whatever reuses its slot. Each
component type lives in its own `Store<T>`, a sparse set: the values sit
packed in one dense array that systems walk start to end, and a sparse
table maps an entity's index to its place there.

## Entity

```fun
pub compound Entity {
  num index;
  num gen;
}
```

A handle to an entity in a `World`.

## World

```fun
pub compound World {
  // The current generation of each slot; odd while the slot is in use.
  Vec<num> gens;
  // Slots free for reuse.
  Vec<num> free_slots;
  num      live;
}
```

Hands out entities and tracks which are alive.

### World.spawn

```fun
pub spawn() Entity
```

A new entity, reusing a despawned one's slot when there is one.

### World.alive

```fun
pub alive(Entity e) flag
```

True when `e` hasn't been despawned.

### World.despawn

```fun
pub despawn(Entity e) flag
```

Ends `e`, returning false when it was already gone. Components stay in
their stores until `Store.prune` or `Store.remove` drops them.

### World.count

```fun
pub count() num
```

How many entities are alive.

### World.free

```fun
pub free()
```

## world_new

```fun
pub fun world_new() World
```

## Store

```fun
pub compound Store<T> {
  // Entity index to dense position, or -1.
  Vec<num>    sparse;
  Vec<T>      values;
  Vec<Entity> owners;
}
```

One component type's values, packed for iteration.

### Store.len

```fun
pub len() num
```

How many entities have this component.

### Store.slot

```fun
pub slot(Entity e) num
```

Where `e`'s value sits in the dense array, or -1.

### Store.has

```fun
pub has(Entity e) flag
```

### Store.insert

```fun
pub insert(Entity e, T value)
```

Gives `e` this component, replacing any value it already had.

### Store.get

```fun
pub get(Entity e) Option<T>
```

A copy of `e`'s value.

### Store.get_ptr

```fun
pub get_ptr(Entity e) T*
```

`e`'s value in place, or nil. Valid until the store next grows or
shrinks.

### Store.remove

```fun
pub remove(Entity e) flag
```

Drops `e`'s value, moving the last one into its place. Returns false
when `e` had none.

### Store.prune

```fun
pub prune(World* world)
```

Drops the values of every entity `world` has despawned.

### Store.at

```fun
pub at(num i) T*
```

The dense value at `i`, from 0 to `len() - 1`, in place.

### Store.owner

```fun
pub owner(num i) Entity
```

The entity owning the dense value at `i`.

### Store.each

```fun
pub each(closure(Entity, T*) void f)
```

Calls `f` with every entity and its value in place.

### Store.free

```fun
pub free()
```

## store_new

```fun
pub fun store_new<T>() Store<T>
```

## Schedule

```fun
pub compound Schedule {
  Vec<closure(f32) void> systems;
}
```

Systems run in the order they were added, each given the step in seconds.

### Schedule.add

```fun
pub add(closure(f32) void system)
```

### Schedule.run

```fun
pub run(f32 dt)
```

### Schedule.free

```fun
pub free()
```

Frees the schedule and every system closure in it.

## schedule_new

```fun
pub fun schedule_new() Schedule
```
