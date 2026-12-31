<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.caps

What a GPU offers beyond the baseline every Whirlwind machine runs, and
the path each feature with a faster way takes on it. A fast path is taken
where the GPU offers what it needs and the path is built; `-paths` forces
either one, to compare them.

## GpuKind

```fun
pub enum GpuKind {
  // None at all: the processor draws.
  Software,
  // One sharing the processor's chip and memory.
  Integrated,
  // One of its own.
  Discrete,
}
```

What sort of GPU a machine has.

## Gpu

```fun
pub compound Gpu {
  str     name;
  GpuKind kind;
  // The memory of its own, in megabytes, 0 where that isn't known.
  num     megabytes;
  flag    traces_rays;
}
```

The GPU a game runs on, for choosing what it's given to draw.

## GpuCaps

```fun
pub compound GpuCaps {
  // The GPU's name and the Vulkan version its driver offers.
  str  device;
  u32  api_version;
  // The GPU writes how many indirect draws to make.
  flag draw_count;
  // 64-bit integer atomics on storage buffers, from fragment shaders as
  // well as compute.
  flag atomics64;
  // Fragment shaders read where in their triangle they are.
  flag barycentrics;
  // Any shader traces rays through acceleration structures.
  flag ray_query;
  // Mesh and task shaders.
  flag mesh_shader;
  // Shaders index arrays of textures by values that differ between
  // invocations, as path tracing reads each hit's material.
  flag texture_arrays;
  // Shaders read images packed into BC7 blocks.
  flag packed_textures;
}
```

### GpuCaps.offers

```fun
pub offers(GpuFeature f) flag
```

Whether the GPU offers everything the fast path of `f` needs.

### GpuCaps.path

```fun
pub path(GpuFeature f) PathTaken
```

The path `f` takes on this GPU, as forced or else the fastest it can.

### GpuCaps.refusal

```fun
pub refusal() str
```

Why the paths forced can't all be taken here, or "" when they can.

### GpuCaps.summary

```fun
pub summary() str
```

One line naming the GPU and the path each feature takes.

### GpuCaps.report

```fun
pub report() str
```

What `ww caps` prints: what the GPU offers and each feature's path.

## GpuFeature

```fun
pub enum GpuFeature {
  DrawCount,
  VisibilityBuffer,
  ComputeRaster,
  RayQuery,
  MeshShaders,
  PackedTextures,
}
```

The features with a fast path on some GPUs and a fallback every GPU runs.

## GPU_FEATURE_COUNT

```fun
pub const num GPU_FEATURE_COUNT = 6;
```

## gpu_feature

```fun
pub fun gpu_feature(num i) GpuFeature
```

The `i`th feature, in the order `ww caps` lists them.

## FeatureInfo

```fun
pub compound FeatureInfo {
  str name;
  str needs;
  str fast;
  str fallback;
}
```

How a feature is named on the command line and described by `ww caps`.

## gpu_feature_info

```fun
pub fun gpu_feature_info(GpuFeature f) FeatureInfo
```

## PathChoice

```fun
pub enum PathChoice {
  Auto,
  Fast,
  Fallback,
}
```

A path forced on the command line, or left to what the GPU offers.

## gpu_path_forced

```fun
pub fun gpu_path_forced(GpuFeature f) PathChoice
```

The path forced for `f`, `.Auto` when none was.

## gpu_paths_force

```fun
pub fun gpu_paths_force(str spec) str
```

Forces paths from a list like `draw-count=fallback,ray-query=fast`, each
feature by its name and `fast`, `fallback` or `auto`. Returns what was
wrong with the list, or "" once every entry is applied.

## PathTaken

```fun
pub compound PathTaken {
  flag fast;
  str  why;
  // Set when the path forced can't be taken on this GPU.
  flag refused;
}
```

The path a feature takes, and why when that isn't simply what the GPU
offers.
