<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.gfx_host

Opens the `Gfx` backend a scene asked for by name: "gl" for OpenGL, the
default, or "vulkan".

## GfxHost

```fun
pub compound GfxHost {
  GlGfx gl;
  VkGfx vk;
  flag vulkan;
}
```

Whichever backend is open, held where it can't move while scenes draw
through it.

### GfxHost.gfx

```fun
pub gfx() Gfx
```

The open backend, to draw through.

### GfxHost.close

```fun
pub close()
```

Closes the window, finishing the recording made of it.

### GfxHost.start_profiling

```fun
pub start_profiling() str
```

Times every render graph pass on the GPU from now on. Returns why it
can't, or "".

### GfxHost.latest_pass_times

```fun
pub latest_pass_times() Vec<PassTime>*
```

Each pass's time on the GPU in the latest frame timed, or nil when
nothing is timed.

### GfxHost.memory_held

```fun
pub memory_held() str
```

How much GPU memory is held and the most that has been, kind by kind,
or "" on OpenGL.

### GfxHost.profile

```fun
pub profile() str
```

Each pass's average time on the GPU since profiling started, a line
each, slowest first.

## gfx_force_window_size_named

```fun
pub fun gfx_force_window_size_named(str size) flag
```

Makes every window opened from now on the size `size` names: 8k, 4k,
1440p, 1080p, 720p or 480p, or WIDTHxHEIGHT. False when it's none.

## gfx_force_window_size

```fun
pub fun gfx_force_window_size(i32 width, i32 height)
```

Makes every window opened from now on `width` by `height`, whatever
size its scene asks for.

## gfx_open

```fun
pub fun gfx_open(GfxHost* host, str gpu, i32 width, i32 height, str title, flag vsync) str
```

Opens backend `gpu` with a `width` by `height` window titled `title`,
or the size forced by `gfx_force_window_size`. Returns why it failed,
or "".

## DEFAULT_FONT

```fun
pub const str DEFAULT_FONT = "assets/fonts/atkinson/AtkinsonHyperlegible-Regular.ttf";
```

The face text is drawn in unless a scene picks another.
