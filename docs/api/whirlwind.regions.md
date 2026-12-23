<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.regions

A shared world cut into regions, each simulated by its own server. Lines
across x and z cut the world into a grid; region `ix + iz * columns`
holds what lies between lines `ix - 1` and `ix` across x and `iz - 1`
and `iz` across z, the outermost reaching to the world's edge.

## RegionMap

```fun
pub compound RegionMap {
  Vec<f32> x;
  Vec<f32> z;
}
```

### RegionMap.count

```fun
pub count() num
```

How many regions there are.

### RegionMap.at

```fun
pub at(f32 x, f32 z) num
```

The region holding the point at `x`, `z`.

### RegionMap.distance

```fun
pub distance(num k, f32 x, f32 z) f32
```

How far the point at `x`, `z` lies outside region `k`, 0 inside it.

### RegionMap.free

```fun
pub free()
```

## region_map

```fun
pub fun region_map(Scene* scene) RegionMap
```

The regions `scene` is cut into.
