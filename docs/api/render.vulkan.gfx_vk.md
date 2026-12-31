<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.gfx_vk

Whirlwind's Vulkan backend for `Gfx`: a GLFW window, the Vulkan device and
swapchain, and the sprite batcher drawing through Vulkan. Each frame is a
render graph: the scene draws into an image of its own, and a last pass
copies it to the window through the post shader, where effects on the
whole frame belong. GPU particles, when turned on, are moved by a compute
pass ahead of the scene and drawn under its sprites. With 3D turned on,
a pass draws the sun's shadow map, a world pass draws lit meshes with
depth sampling it into an image of linear light, anti-aliasing blends
that into the frames before it, tone mapping brings it into the scene,
and the sprites go over them.

## VkGfx

```fun
pub compound VkGfx {
  Window         window;
  VkContext      ctx;
  SpriteBatch    batch;
  // The batch's Vulkan side, which owns the textures.
  VkQuads*       quads;
  VkRenderGraph  graph;
  // Draws a sampled image over the whole frame.
  GpuPipeline    post;
  // Bloom, exposure and tone mapping, from the world's linear light to
  // what the window shows.
  Lens*          lens;
  // Blends the world into the frames before it, once 3D is on; which of
  // two history images it writes this frame, and whether the other holds
  // a history of this size to blend with.
  Taa*           taa;
  // What's drawn for an upscaling library, made when there first is one.
  UpscalePasses* upscaling;
  num            taa_flip;
  flag           taa_history;
  // The sky from the camera, this frame's graph's buffer for it, or -1
  // when the sky isn't drawn from the atmosphere.
  num            sky_view;
  // The clouds the camera sees, marched this frame, or -1.
  num            cloud_view;
  u32            taa_width;
  u32            taa_height;
  // Particles living on the GPU, or nil.
  GpuParticles*  particles;
  // Lit 3D meshes, or nil.
  Render3D*      world;
  Color          clear;
  // False for a frame there was nothing to draw into, as while minimized.
  flag           live;
  f64            started;
  f64            frame_start;
  f32            last_frame;
  // Frames counted toward the current one-second `fps` window.
  num            window_frames;
  f64            window_start;
  num            shown_fps;
  // Wheel movement for the frame in progress.
  f32            frame_wheel;
  str            pending_shot;
}
```

### VkGfx.particles_on

```fun
pub particles_on(num count) str
```

Turns on `count` particles living on the GPU. Returns why it failed,
or "".

### VkGfx.world_on

```fun
pub world_on(str* failed) Render3D*
```

Turns on 3D drawing, and returns what draws it. Returns nil and sets
`failed` when it couldn't be set up.

### VkGfx.begin_frame

```fun
pub begin_frame(Color clear)
```

### VkGfx.end_frame

```fun
pub end_frame()
```

### VkGfx.should_close

```fun
pub should_close() flag
```

### VkGfx.show_as

```fun
pub show_as(Showing d)
```

### VkGfx.focused

```fun
pub focused() flag
```

### VkGfx.quit

```fun
pub quit()
```

### VkGfx.width

```fun
pub width() f32
```

### VkGfx.height

```fun
pub height() f32
```

### VkGfx.camera

```fun
pub camera(Cam2D cam)
```

### VkGfx.screen

```fun
pub screen()
```

### VkGfx.sprite

```fun
pub sprite(
  Tex2D     tex,
  Rectangle src,
  f32       x,
  f32       y,
  f32       w,
  f32       h,
  f32       degrees,
  Color     tint
)
```

### VkGfx.relief

```fun
pub relief(Relief* land, ReliefView* view)
```

### VkGfx.fade

```fun
pub fade(Rectangle r, Color from, Color to)
```

### VkGfx.rect

```fun
pub rect(Rectangle r, Color color)
```

### VkGfx.text

```fun
pub text(str s, f32 x, f32 y, f32 size, Color color)
```

### VkGfx.text_width

```fun
pub text_width(str s, f32 size) f32
```

### VkGfx.use_font

```fun
pub use_font(str path) str
```

### VkGfx.upload

```fun
pub upload(u8* rgba, i32 w, i32 h) Tex2D
```

### VkGfx.unload

```fun
pub unload(Tex2D tex)
```

### VkGfx.key_down

```fun
pub key_down(Key key) flag
```

### VkGfx.key_pressed

```fun
pub key_pressed(Key key) flag
```

### VkGfx.typed

```fun
pub typed() str
```

### VkGfx.mouse_down

```fun
pub mouse_down(MouseButton button) flag
```

### VkGfx.mouse_x

```fun
pub mouse_x() f32
```

### VkGfx.mouse_y

```fun
pub mouse_y() f32
```

### VkGfx.hold_mouse

```fun
pub hold_mouse(flag on)
```

### VkGfx.mouse_held

```fun
pub mouse_held() flag
```

### VkGfx.mouse_moved_x

```fun
pub mouse_moved_x() f32
```

### VkGfx.mouse_moved_y

```fun
pub mouse_moved_y() f32
```

### VkGfx.wheel

```fun
pub wheel() f32
```

### VkGfx.pads

```fun
pub pads() Pads
```

### VkGfx.time

```fun
pub time() f64
```

A recording's time goes by its pictures, however long each takes.

### VkGfx.frame_time

```fun
pub frame_time() f32
```

### VkGfx.fps

```fun
pub fps() num
```

### VkGfx.gpu_time

```fun
pub gpu_time() f32
```

### VkGfx.gpu

```fun
pub gpu() Gpu
```

### VkGfx.gpu_memory

```fun
pub gpu_memory() MemoryUse
```

### VkGfx.screenshot

```fun
pub screenshot(str path)
```

### VkGfx.name

```fun
pub name() str
```

## vk_gfx_open

```fun
pub fun vk_gfx_open(i32 width, i32 height, str title, flag vsync, VkGfx* out) str
```

Opens a window and sets up Vulkan and the batcher. `vsync` waits for the
display between frames. Returns why it failed, or "".

## vk_caps_probe

```fun
pub fun vk_caps_probe(GpuCaps* out) str
```

Opens Vulkan on a hidden window just long enough to read what the GPU
offers into `out`. Returns why opening failed, or "", and fills `out`
even when the failure is a path `-paths` forced that this GPU can't take.

## vk_gfx_close

```fun
pub fun vk_gfx_close(VkGfx* g)
```
