<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.gl.batch_gl

The sprite batcher's OpenGL side: one vertex array, a dynamic vertex
buffer refilled for each draw, and an index buffer shared by every quad.

## GlQuads

```fun
pub compound GlQuads {
  GL*              gl;
  u32              program;
  // What draws a map in relief, where it reads what it's told, and the
  // vertices it has none of.
  u32              relief;
  i32[RELIEF_TOLD] relief_at;
  u32              bare;
  u32              vao;
  u32              vbo;
  u32              ibo;
  i32              projection_at;
  i32              texture_at;
  GpuTexture       white;
  GpuTexture       font;
}
```

### GlQuads.set_projection

```fun
pub set_projection(Mat4 projection)
```

### GlQuads.draw_quads

```fun
pub draw_quads(f32* verts, num quads, u32 texture)
```

### GlQuads.draw_relief

```fun
pub draw_relief(u32 texture, f32* view)
```

### GlQuads.upload_texture

```fun
pub upload_texture(u8* rgba, i32 w, i32 h) GpuTexture
```

### GlQuads.unload_texture

```fun
pub unload_texture(GpuTexture tex)
```

### GlQuads.release

```fun
pub release()
```

## batch_new

```fun
pub fun batch_new(GL* gl, num capacity) Result<SpriteBatch, str>
```

A sprite batch drawing through OpenGL, up to `capacity` quads per draw
call.
