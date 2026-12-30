<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.residency

Which pages of streamed data are loaded, within a budget: each frame,
the pages wanted lately are loaded, those whose parents already are,
and when the budget is spent the pages unused the longest make room,
any page's children going before it. Nothing here touches memory;
callers move the data for what `plan` decides.

A page `plan` starts loading is only loading until the caller says its
data has `arrived`: its cost is counted and its parents are kept from
the start, but its own children wait for it to arrive.

## RECENT_FRAMES

```fun
pub const num RECENT_FRAMES = 2;
```

Frames a page counts as wanted or used after it last was.

## PageState

```fun
pub compound PageState {
  // The pages that must be loaded before this one.
  Vec<num> parents;
  // How many of the pages that need this one are loaded.
  num      loaded_children;
  // What it costs loaded, in whatever unit the budget is in.
  num      cost;
  // How much is missing without it: those missing most load first.
  f32      missing;
  flag     loaded;
  // Started loading, its data not here yet.
  flag     loading;
  // Always loaded, and never made room by.
  flag     pinned;
  flag     removed;
  num      last_used;
  num      last_wanted;
}
```

## Residency

```fun
pub compound Residency {
  Vec<PageState> pages;
  num            budget;
  num            used;
  // Whether pages nobody wants yet are loaded too, those missing most
  // first, while more than a quarter of the budget would stay free: so
  // what comes into view is mostly there already.
  flag           fills;
  // The pages that may make room at frame `gathered`, unused longest first,
  // and how many of them have been looked at.
  Vec<num>       oldest;
  num            looked;
  num            gathered;
}
```

### Residency.add

```fun
pub add(num id, Vec<num>* parents, num cost, flag pinned)
```

Adds a page costing `cost`, needing `parents` loaded first, at
number `id` (pages may be added in any order); `pinned` keeps it
loaded from the next plan on.

### Residency.weigh

```fun
pub weigh(num id, f32 missing)
```

Says how much is missing while page `id` isn't loaded, such as how far
off what's drawn in its place is.

### Residency.remove

```fun
pub remove(num id, Vec<num>* evicted)
```

Forgets page `id`; a loaded one is reported in `evicted` so its data
can go.

### Residency.wanted

```fun
pub wanted(num id, num frame)
```

### Residency.used_at

```fun
pub used_at(num id, num frame)
```

### Residency.is_loaded

```fun
pub is_loaded(num id) flag
```

### Residency.is_loading

```fun
pub is_loading(num id) flag
```

### Residency.arrived

```fun
pub arrived(num id)
```

Page `id`, which `plan` started loading, has its data here.

### Residency.plan

```fun
pub plan(num frame, num max_loads, Vec<num>* loads, Vec<num>* evictions)
```

Decides this frame's changes: pinned pages and those wanted lately
are loaded, at most `max_loads` of them, parents before children and
those missing most before the rest,
pages unused the longest evicted to keep within the budget. Appends
what to load to `loads` and what to drop to `evictions`.

### Residency.make_way

```fun
pub make_way(num frame, num count, Vec<num>* evictions)
```

Drops up to `count` of the pages unused longest, whatever the budget
has left, for when there's no room in one piece; appends them to
`evictions`.

### Residency.undo_load

```fun
pub undo_load(num id)
```

Takes back a load `plan` decided that couldn't be carried out, such
as for want of space.

### Residency.free

```fun
pub free()
```

## residency_new

```fun
pub fun residency_new(num budget) Residency
```
