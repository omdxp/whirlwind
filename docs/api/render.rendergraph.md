<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.rendergraph

A render graph's plan, independent of any GPU API. Passes declare the
images and buffers they write and read; the plan keeps only the passes
whose output reaches the frame shown, in the order they were added, and
works out how each resource's use changes between them, which a backend
turns into barriers. Resources keep their last use from one frame to
the next, so a frame waits for the previous one's work on them.

## RgAccess

```fun
pub enum RgAccess {
  // Not used yet; its contents are undefined.
  Fresh,
  // Drawn into as a color attachment.
  ColorWrite,
  // Read by a fragment shader through a sampler.
  Sampled,
  // Read by a compute shader.
  ComputeRead,
  // Written, and read, by a compute shader or a buffer fill.
  ComputeWrite,
  // Read while drawing: by a vertex or fragment shader, or as indirect
  // draw counts.
  DrawRead,
  // Written, and read, by a fragment shader while drawing.
  DrawWrite,
  // Tested and written as the depth attachment.
  DepthWrite,
  // Read as vertices by a build of an acceleration structure.
  BuildInput,
  // Built, or updated, as an acceleration structure.
  Build,
  // Traced by ray queries from fragment or compute shaders.
  Traced,
}
```

How a pass uses an image.

## rg_is_write

```fun
pub fun rg_is_write(RgAccess a) flag
```

Whether `a` writes the resource.

## RgUse

```fun
pub compound RgUse {
  num      image;
  RgAccess access;
  // For a color write: whether to clear first, and to what.
  flag     clear;
  f32[4]   color;
}
```

One resource a pass uses.

## RgPass

```fun
pub compound RgPass {
  str        name;
  Vec<RgUse> uses;
}
```

## RgImage

```fun
pub compound RgImage {
  str      name;
  flag     backbuffer;
  flag     buffer;
  flag     depth;
  // Its last use, carried over to the next frame.
  RgAccess last;
}
```

One resource the graph knows: the frame shown, an image of its own, or
a buffer.

## RgTransition

```fun
pub compound RgTransition {
  num      pass;
  num      image;
  RgAccess from;
  RgAccess to;
}
```

A change in how an image is used, from `from` to `to`, needed before
pass `pass` runs.

## RenderGraph

```fun
pub compound RenderGraph {
  Vec<RgImage>      images;
  Vec<RgPass>       passes;
  // Filled by `plan`: the passes to run, in order, and the transitions
  // before each.
  Vec<num>          order;
  Vec<RgTransition> transitions;
}
```

### RenderGraph.image

```fun
pub image(str name, flag backbuffer) num
```

The image named `name`, added the first time it's asked for.

### RenderGraph.buffer

```fun
pub buffer(str name) num
```

The buffer named `name`, added the first time it's asked for.

### RenderGraph.pass

```fun
pub pass(str name) num
```

Adds a pass for this frame and returns its index.

### RenderGraph.writes

```fun
pub writes(num pass, num image, flag clear, f32 r, f32 g, f32 b, f32 a)
```

Pass `pass` draws into `image`, cleared to `color` first when `clear`.

### RenderGraph.writes_depth

```fun
pub writes_depth(num pass, num image, flag clear)
```

Pass `pass` tests and writes depth image `image`, cleared to the far
plane first when `clear`.

### RenderGraph.reads

```fun
pub reads(num pass, num image)
```

Pass `pass` samples `image`.

### RenderGraph.compute_reads

```fun
pub compute_reads(num pass, num image)
```

Pass `pass` reads `image` from a compute shader.

### RenderGraph.computes

```fun
pub computes(num pass, num buffer)
```

Pass `pass` writes buffer `buffer` from a compute shader.

### RenderGraph.draws_from

```fun
pub draws_from(num pass, num buffer)
```

Pass `pass` draws from buffer `buffer`, as vertices or draw counts.

### RenderGraph.draws_into

```fun
pub draws_into(num pass, num buffer)
```

Pass `pass` writes buffer `buffer` from its fragment shaders.

### RenderGraph.builds_from

```fun
pub builds_from(num pass, num buffer)
```

Pass `pass` builds acceleration structures reading buffer `buffer`'s
vertices.

### RenderGraph.builds

```fun
pub builds(num pass, num buffer)
```

Pass `pass` builds the acceleration structure in buffer `buffer`.

### RenderGraph.traces

```fun
pub traces(num pass, num buffer)
```

Pass `pass` traces rays through the acceleration structure in buffer
`buffer`.

### RenderGraph.plan

```fun
pub plan()
```

Works out `order` and `transitions` for this frame's passes.

### RenderGraph.next_frame

```fun
pub next_frame()
```

Drops this frame's passes, keeping the images and their last uses.

### RenderGraph.free

```fun
pub free()
```

## render_graph_new

```fun
pub fun render_graph_new() RenderGraph
```
