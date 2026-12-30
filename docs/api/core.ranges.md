<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# core.ranges

Hands out runs of slots in a fixed-size store, such as a GPU buffer
shared by many meshes: each run is a first slot and a count, given back
when no longer used. Runs given back next to each other join up, so the
store doesn't splinter into pieces too small to reuse.

## Ranges

```fun
pub compound Ranges {
  // Slots in all.
  num        capacity;
  // Slots past `end` have never been handed out; the free runs before it
  // are in order of where they start.
  num        end;
  Vec<Range> free_runs;
}
```

### Ranges.take

```fun
pub take(num count) num
```

Where a run of `count` free slots starts, now taken, or -1 when there
is no such run.

### Ranges.grow

```fun
pub grow(num capacity)
```

Makes room for `capacity` slots, no fewer than there were.

### Ranges.give

```fun
pub give(num first, num count)
```

Gives back the run of `count` slots from `first`, taken earlier.

### Ranges.used

```fun
pub used() num
```

Slots taken now.

### Ranges.free

```fun
pub free()
```

## ranges

```fun
pub fun ranges(num capacity) Ranges
```

A store of `capacity` slots, all free.
