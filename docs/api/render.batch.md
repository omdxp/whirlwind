<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.batch

A 2D sprite batcher. Quads collect in one vertex buffer and go to the GPU
in a single draw call each time the texture changes or the buffer fills,
so thousands of sprites from one atlas cost a handful of draw calls.
What draws them is a `QuadSink`: `batch_gl` for OpenGL, `batch_vk` for
Vulkan.

## QuadSink

```fun
pub shape QuadSink {
  // Draws everything that follows through `projection`.
  set_projection(Mat4 projection);
  // Draws `quads` quads, four vertices each, from `verts` with `texture`.
  draw_quads(f32* verts, num quads, u32 texture);
  // Draws a map in relief from its picture `texture`, as the 32 floats at
  // `view` say.
  draw_relief(u32 texture, f32* view);
  // Uploads `w` by `h` RGBA pixels, top row first, as a texture.
  upload_texture(u8* rgba, i32 w, i32 h) GpuTexture;
  // Frees a texture `upload_texture` made.
  unload_texture(GpuTexture tex);
  // Frees what the sink holds on the GPU.
  release();
}
```

Where a batch's quads are drawn.

## FLOATS_PER_VERTEX

```fun
pub const num FLOATS_PER_VERTEX = 8;
```

Floats per vertex: position, texture coordinate, color.

## BYTES_PER_VERTEX

```fun
pub const num BYTES_PER_VERTEX  = 32;
```

## SpriteBatch

```fun
pub compound SpriteBatch {
  QuadSink      sink;
  // The sink's own memory, freed with the batch.
  raw*          sink_memory;
  f32*          verts;
  // Quads waiting in `verts`, and how many fit.
  num           count;
  num           capacity;
  u32           texture;
  // A single white texel, so plain rectangles share the sprite path.
  GpuTexture    white;
  // The font's glyph atlas, 16 by 8 glyphs of 8 by 8 pixels.
  GpuTexture    font;
  // Draw calls and quads since `begin`.
  num           draw_calls;
  num           quads;
  // Frames begun.
  num           frame;
  // The TrueType face text is drawn in, or nil for the built-in 8 by 8
  // glyphs, and the sizes it has been baked at so far.
  TtfFont*      face;
  // The face the pictures of controls come from while `face` has none, or
  // nil.
  TtfFont*      icons;
  Vec<FaceSize> sizes;
  // Physical pixels to a screen unit: 2 on most high-density displays.
  // Faces bake at their size times this, so text stays sharp.
  f32           pixel_scale;
}
```

### SpriteBatch.begin

```fun
pub begin(Mat4 projection)
```

Starts a frame drawn through `projection`.

### SpriteBatch.set_projection

```fun
pub set_projection(Mat4 projection)
```

Draws what's waiting, then draws everything after through
`projection`, as when switching from the world camera to the screen.

### SpriteBatch.flush

```fun
pub flush()
```

Sends every waiting quad to the GPU.

### SpriteBatch.end

```fun
pub end()
```

Ends the frame.

### SpriteBatch.sprite

```fun
pub sprite(
  GpuTexture tex,
  f32        sx,
  f32        sy,
  f32        sw,
  f32        sh,
  f32        x,
  f32        y,
  f32        w,
  f32        h,
  f32        degrees,
  Color      tint
)
```

Draws the `sw` by `sh` pixel region of `tex` at `sx, sy` as a `w` by
`h` quad centered on `x, y`, turned by `degrees`.

### SpriteBatch.relief

```fun
pub relief(u32 texture, f32* view)
```

A map in relief from its picture `texture`, as the 32 floats at `view`
say, over what's drawn before it and under what's drawn after.

### SpriteBatch.fade

```fun
pub fade(f32 x, f32 y, f32 w, f32 h, Color from, Color to)
```

A rectangle with its top-left corner at `x, y`, going evenly over from
`from` at its left to `to` at its right.

### SpriteBatch.rect

```fun
pub rect(f32 x, f32 y, f32 w, f32 h, Color color)
```

A filled rectangle with its top-left corner at `x, y`.

### SpriteBatch.set_face

```fun
pub set_face(TtfFont* face)
```

Draws text in `face` from now on, baking it at each size the first
time that size is drawn; nil goes back to the built-in glyphs. The
batch keeps `face` and frees it with the next one, or itself.

### SpriteBatch.set_pixel_scale

```fun
pub set_pixel_scale(f32 scale)
```

How many physical pixels a screen unit covers, as the window says.

### SpriteBatch.text_width

```fun
pub text_width(str s, f32 size) f32
```

How wide `text` draws `s` at `size`.

### SpriteBatch.text

```fun
pub text(str s, f32 x, f32 y, f32 size, Color color)
```

Draws `s` with its top-left corner at `x, y`: in the face set with
`set_face` at an em size of `size`, else in the built-in 8 by 8
glyphs, `size` pixels square.

### SpriteBatch.free

```fun
pub free()
```

Frees the batch and its sink, the sink's textures with it.

## font_atlas_pixels

```fun
pub fun font_atlas_pixels() u8*
```

The font atlas's pixels, 128 by 64, from the built-in 8 by 8 glyphs:
white where a glyph has ink, transparent elsewhere. The caller frees them.

## quad_indices

```fun
pub fun quad_indices(num capacity) u32*
```

Indices drawing `capacity` quads as two triangles each over their four
corners. The caller frees them.

## sprite_batch_new

```fun
pub fun sprite_batch_new(
  QuadSink   sink,
  raw*       sink_memory,
  num        capacity,
  GpuTexture white,
  GpuTexture font
) SpriteBatch
```

A batch of up to `capacity` quads per draw call into `sink`, with
`white` and `font` already uploaded by the backend. `sink_memory`, when
not nil, is freed with the batch.

## text_width_px

```fun
pub fun text_width_px(str s, f32 size) f32
```

The width `s` draws at in `text` with glyphs `size` pixels square.
