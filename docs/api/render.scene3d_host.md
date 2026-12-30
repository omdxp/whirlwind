<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.scene3d_host

The 3D renderer this build uses. Scenes hold a `SceneRenderer*` and call
it directly: the renderer is chosen here, at build time, so queuing
thousands of draws a frame pays no dispatch through the `Scene3D` shape.
Each renderer still implements that shape, so the compiler checks it
keeps the contract, and changing renderers is changing this alias.

## SceneRenderer

```fun
pub als SceneRenderer = Render3D;
```

## scene3d_open

```fun
pub fun scene3d_open(GfxHost* host, str* failed) SceneRenderer*
```

The window's 3D renderer, made the first time it's asked for, or nil
with why in `failed`. It draws with the window's backend, so the window
must be open on Vulkan.

## upscaling_here

```fun
pub fun upscaling_here(Upscaling how) flag
```

Whether this machine has what `how` builds pictures up with.
