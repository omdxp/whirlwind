<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# platform.glfw

GLFW, loaded while the program runs: windows, OpenGL contexts, input and
time. A window is an opaque handle, `raw*`, as GLFW gives it.
scripts/fetch-glfw.sh puts the library in vendor/glfw.

## GamepadState

```fun
pub compound GamepadState {
  u8[15] buttons;
  f32[6] axes;
}
```

The state of every gamepad button and axis at once.

## WindowIcon

```fun
pub compound WindowIcon {
  i32 width;
  i32 height;
  u8* pixels;
}
```

A picture for a window's icon, rows of RGBA from the top.

## VideoMode

```fun
pub compound VideoMode {
  i32 width;
  i32 height;
  i32 red;
  i32 green;
  i32 blue;
  i32 rate;
}
```

What a screen can be set to: its size, how many bits each colour has, and
how many pictures a second it shows.

## Glfw

```fun
pub compound Glfw {
  Library                         library;
  fun() i32                       Init;
  fun() void                      Terminate;
  fun(i32, i32) void              WindowHint;
  fun(i32, i32, str, raw*, raw*) raw* CreateWindow;
  fun(raw*) void                  DestroyWindow;
  fun(raw*) void                  ShowWindow;
  fun(raw*, i32, WindowIcon*) void SetWindowIcon;
  fun(raw*) i32                   WindowShouldClose;
  fun(raw*, i32) void             SetWindowShouldClose;
  fun(raw*) void                  MakeContextCurrent;
  fun(i32) void                   SwapInterval;
  fun(raw*) void                  SwapBuffers;
  fun() void                      PollEvents;
  fun() f64                       GetTime;
  fun(str) raw*                   GetProcAddress;
  fun(raw*, i32*, i32*) void      GetFramebufferSize;
  fun(raw*, i32*, i32*) void      GetWindowSize;
  fun(raw*, i32) i32              GetKey;
  fun(raw*, i32) i32              GetMouseButton;
  fun(raw*, f64*, f64*) void      GetCursorPos;
  fun(raw*, i32, i32) void        SetInputMode;
  fun() i32                       RawMouseMotionSupported;
  fun(raw*, fun(raw*, f64, f64) void) raw* SetScrollCallback;
  fun(raw*, fun(raw*, u32) void) raw* SetCharCallback;
  fun(raw*, fun(raw*, i32, i32, i32, i32) void) raw* SetKeyCallback;
  fun(i32) i32                    JoystickIsGamepad;
  fun(i32, GamepadState*) i32     GetGamepadState;
  fun(i32) str                    GetGamepadName;
  fun() raw*                      GetPrimaryMonitor;
  fun(i32*) raw**                 GetMonitors;
  fun(raw*) str                   GetMonitorName;
  fun(raw*, i32*, i32*) void      GetMonitorPos;
  fun(raw*) VideoMode*            GetVideoMode;
  fun(raw*, i32*) VideoMode*      GetVideoModes;
  fun(raw*, raw*, i32, i32, i32, i32, i32) void SetWindowMonitor;
  fun(raw*, i32, i32) void        SetWindowAttrib;
  fun(raw*, i32) i32              GetWindowAttrib;
  fun(str*) i32                   GetError;
  // Hands GLFW the Vulkan loader's `vkGetInstanceProcAddr`, so GLFW uses the
  // loader Whirlwind found instead of searching for one itself. Call before
  // `Init`.
  fun(raw*) void                  InitVulkanLoader;
  fun(u32*) str*                  GetRequiredInstanceExtensions;
  fun(raw*, raw*, raw*, u64*) i32 CreateWindowSurface;
}
```

The GLFW functions Whirlwind calls.

## glfw

```fun
pub Glfw glfw;
```

GLFW keeps its state for the whole program, so there's one, loaded by
`glfw_load`.

## glfw_library

```fun
pub fun glfw_library() str
```

Where GLFW is, from the engine's own directory.

## glfw_load

```fun
pub fun glfw_load() str
```

Loads GLFW the first time it's called; why it couldn't, or "".

## GLFW_TRUE

```fun
pub const i32 GLFW_TRUE       = 1;
```

## GLFW_FALSE

```fun
pub const i32 GLFW_FALSE      = 0;
```

## GLFW_PRESS

```fun
pub const i32 GLFW_PRESS      = 1;
```

## GLFW_REPEAT

```fun
pub const i32 GLFW_REPEAT     = 2;
```

## GLFW_CURSOR

```fun
pub const i32 GLFW_CURSOR     = 0x00033001;
```

## GLFW_RAW_MOUSE_MOTION

```fun
pub const i32 GLFW_RAW_MOUSE_MOTION = 0x00033005;
```

## GLFW_CURSOR_NORMAL

```fun
pub const i32 GLFW_CURSOR_NORMAL = 0x00034001;
```

## GLFW_CURSOR_DISABLED

```fun
pub const i32 GLFW_CURSOR_DISABLED = 0x00034003;
```

## GLFW_FOCUSED

```fun
pub const i32 GLFW_FOCUSED    = 0x00020001;
```

## GLFW_VISIBLE

```fun
pub const i32 GLFW_VISIBLE    = 0x00020004;
```

## GLFW_RESIZABLE

```fun
pub const i32 GLFW_RESIZABLE  = 0x00020003;
```

## GLFW_DECORATED

```fun
pub const i32 GLFW_DECORATED  = 0x00020005;
```

## GLFW_SAMPLES

```fun
pub const i32 GLFW_SAMPLES    = 0x0002100D;
```

## GLFW_CLIENT_API

```fun
pub const i32 GLFW_CLIENT_API = 0x00022001;
```

## GLFW_NO_API

```fun
pub const i32 GLFW_NO_API     = 0;
```

## GLFW_CONTEXT_VERSION_MAJOR

```fun
pub const i32 GLFW_CONTEXT_VERSION_MAJOR = 0x00022002;
```

## GLFW_CONTEXT_VERSION_MINOR

```fun
pub const i32 GLFW_CONTEXT_VERSION_MINOR = 0x00022003;
```

## GLFW_OPENGL_FORWARD_COMPAT

```fun
pub const i32 GLFW_OPENGL_FORWARD_COMPAT = 0x00022006;
```

## GLFW_OPENGL_PROFILE

```fun
pub const i32 GLFW_OPENGL_PROFILE = 0x00022008;
```

## GLFW_OPENGL_CORE_PROFILE

```fun
pub const i32 GLFW_OPENGL_CORE_PROFILE = 0x00032001;
```
