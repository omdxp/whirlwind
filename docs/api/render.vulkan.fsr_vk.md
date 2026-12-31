<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.fsr_vk

AMD's FidelityFX Super Resolution 3.1 as an upscaler, through the library
AMD builds and signs, loaded while the program runs.
scripts/fetch-fsr.sh puts it in vendor/fsr; it's for Windows alone, and
runs on any maker's GPU.

## Fsr

```fun
pub compound Fsr {
  VkContext*                 ctx;
  Library                    library;
  fun(raw**, FfxHeader*, raw*) u32 CreateContext;
  fun(raw**, raw*) u32       DestroyContext;
  fun(raw**, FfxHeader*) u32 Dispatch;
  // What it keeps from frame to frame, nil until it's ready, and the size
  // of the pictures that's for.
  raw*                       kept;
  u32                        width;
  u32                        height;
  // Whether anything's been built since it was made ready, and whether it
  // has failed, for good.
  flag                       begun;
  flag                       failed;
}
```

### Fsr.ready

```fun
pub ready(u32 width, u32 height) flag
```

### Fsr.record

```fun
pub record(UpscaleFrame* f)
```

### Fsr.free

```fun
pub free()
```

## fsr_library

```fun
pub fun fsr_library() str
```

Where the library is, from the engine's own directory.

## fsr_here

```fun
pub fun fsr_here() flag
```

Whether this machine has it, without opening it.

## fsr_new

```fun
pub fun fsr_new(VkContext* c) Result<Fsr*, str>
```

Opens the library for upscaling on `c`.
