<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.sprite

Sprites drawn from texture atlases, frame animation, and a CPU-side
canvas for drawing atlas images in code. The renderer batches every
sprite that shares a texture into one draw call, so one atlas per scene
keeps thousands of sprites cheap.

## Atlas

```fun
pub compound Atlas {
  Tex2D texture;
  num   cols;
  num   rows;
  f32   cell_w;
  f32   cell_h;
}
```

A texture cut into a grid of equal cells.

### Atlas.count

```fun
pub count() num
```

How many cells there are.

### Atlas.frame

```fun
pub frame(num i) Rectangle
```

The rectangle of cell `i`, counting left to right then top to bottom.
Wraps past the last cell.

### Atlas.draw

```fun
pub draw(Gfx g, num i, Vector2 pos, f32 scale, f32 degrees, Color tint)
```

Draws cell `i` centered at `pos`, `scale` times its size, turned by
`degrees`.

## atlas_grid

```fun
pub fun atlas_grid(Tex2D texture, num cols, num rows) Atlas
```

An atlas over `texture` with `cols` by `rows` cells.

## Anim

```fun
pub compound Anim {
  num  first;
  num  count;
  f32  fps;
  flag looping;
}
```

A run of atlas cells played as an animation.

### Anim.frame_at

```fun
pub frame_at(f32 seconds) num
```

The atlas cell to show `seconds` into the animation. A one-shot
animation holds its last cell.

## Canvas

```fun
pub compound Canvas {
  u8* pixels;
  num width;
  num height;
}
```

RGBA pixels drawn in code, then uploaded as a texture.

### Canvas.put

```fun
pub put(num x, num y, Color c)
```

Sets one pixel; anything off the canvas is ignored.

### Canvas.get

```fun
pub get(num x, num y) Color
```

The pixel at `x, y`, or transparent black off the canvas.

### Canvas.fill_rect

```fun
pub fill_rect(num x, num y, num w, num h, Color c)
```

### Canvas.fill_circle

```fun
pub fill_circle(num cx, num cy, num radius, Color c)
```

A filled circle centered on pixel `cx, cy`.

### Canvas.to_texture

```fun
pub to_texture(Gfx g) Tex2D
```

Uploads the pixels as a texture through `g`. The canvas stays valid.

### Canvas.free

```fun
pub free()
```

## canvas_new

```fun
pub fun canvas_new(num width, num height) Canvas
```
