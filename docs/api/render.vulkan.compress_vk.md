<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.compress_vk

Packing images into BC7 blocks on the GPU as they're loaded, which hold
what they did in a quarter of the memory, and are read from it as much
faster. Where the GPU can't read them, images stay as they are.

## ImagePacker

```fun
pub compound ImagePacker {
  VkContext*  ctx;
  u64         layout;
  u64         pool;
  u64         set;
  u64         sampler;
  GpuPipeline pipe;
  // What's packed, on its way into its image; as large as the largest yet.
  GpuBuffer   blocks;
  u64         room;
}
```

### ImagePacker.pack_into

```fun
pub pack_into(GpuImage* from, flag srgb, GpuImage* to, num layer, flag fresh) flag
```

Packs every level of `from`, which shaders read and is `srgb` or
isn't, into layer `layer` of `to`, a packed image of its size and
levels: one new when `fresh`, else one shaders read. It's done when
this returns; false when there's no memory to do it in.

### ImagePacker.pack

```fun
pub pack(GpuImage from, u32 format) GpuImage
```

`from`, an image in `format` that shaders read, packed, and freed for
it; or as it was, where it's too small to be worth it or there's no
memory for both at once.

### ImagePacker.free

```fun
pub free()
```

## packed_format

```fun
pub fun packed_format(u32 format) u32
```

The packed format for what's in `format`.

## worth_packing

```fun
pub fun worth_packing(u32 width, u32 height) flag
```

Whether an image `width` by `height` is worth packing.

## image_packer_new

```fun
pub fun image_packer_new(VkContext* c) Result<ImagePacker*, str>
```

A packer on `c`, or nil where its GPU reads no packed images, or was
told not to.
