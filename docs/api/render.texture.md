<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.texture

Textures in GPU memory, uploaded from RGBA pixels.

## GpuTexture

```fun
pub compound GpuTexture {
  u32 id;
  i32 width;
  i32 height;
}
```

A 2D texture and its size in pixels.

## texture_from_rgba

```fun
pub fun texture_from_rgba(GL* gl, u8* pixels, i32 width, i32 height, flag smooth) GpuTexture
```

Uploads `width` by `height` RGBA pixels, top row first. `smooth` blends
between texels when scaled; otherwise each texel stays a sharp square,
as pixel art wants.

## texture_free

```fun
pub fun texture_free(GL* gl, GpuTexture* t)
```
