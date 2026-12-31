<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.virtual_textures_vk

Virtual meshes' textures: base colour, metal and roughness, and normal,
each a layer of an array every virtual mesh shares, since one indirect
draw draws them all. A layer is `VIRTUAL_TEXTURE_SIZE` square, or less
where textures are kept smaller, with every mip level, blitted from a material's own images, packed into
blocks where the GPU reads them, and the arrays grow, copied over, as
more layers are wanted.

## VIRTUAL_TEXTURE_SIZE

```fun
pub const u32 VIRTUAL_TEXTURE_SIZE = 1024;
```

## VirtualTextures

```fun
pub compound VirtualTextures {
  VkContext*    ctx;
  // Base colour in sRGB, then metal-roughness and normal.
  GpuImage[3]   arrays;
  // What packs the layers, or nil where they're left as they are, and,
  // sRGB then plain, an image of one layer's size each is made in first.
  ImagePacker*  packer;
  GpuImage[2]   bench;
  num           capacity;
  // A layer's texels across.
  u32           side;
  // What each layer holds and how many materials read it.
  Vec<LayerUse> used;
}
```

### VirtualTextures.view

```fun
pub view(num k) u64
```

The view of array `k`: base colour, metal-roughness or normal.

### VirtualTextures.resize

```fun
pub resize(u32 side, closure(u64) GpuImage* held) flag
```

Makes every layer `side` across instead: a smaller one of the levels it
has, a larger one afresh from the images it was laid from, as `held`
finds them. Nothing the GPU has yet to do may read the arrays, whose
views change. False, and all as it was, when there's no memory for it.

### VirtualTextures.renamed

```fun
pub renamed(u64 was, u64 now)
```

Knows the layers laid from `was` by `now`, the same image at another
size.

### VirtualTextures.add

```fun
pub add(GpuImage* base, GpuImage* metal_rough, GpuImage* normal, flag* grew) num
```

Puts the top levels of `base`, `metal_rough` and `normal`, each in
the layout shaders read, into a free layer, growing the arrays when
none is, and sets `grew` when it did, their views changed. The layer,
or -1 when there's no memory for one. Materials of the same textures
share one.

### VirtualTextures.remove

```fun
pub remove(num layer)
```

Gives layer `layer` back, to be used again once no material and no
frame reads it.

### VirtualTextures.free

```fun
pub free()
```

## virtual_textures_new

```fun
pub fun virtual_textures_new(VkContext* c, ImagePacker* packer) Result<VirtualTextures*, str>
```

Sets up arrays of one layer on `c`, packed by `packer` where that isn't
nil.
