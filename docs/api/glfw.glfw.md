<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# glfw.glfw

GLFW bindings: windows, OpenGL contexts, input and time. A window is an
opaque handle, `raw*`, as GLFW gives it.

`scripts/fetch-glfw.sh` puts GLFW's static library in vendor/glfw on
macOS and Windows; Linux links the system's GLFW.

## GamepadState

```fun
pub compound GamepadState {
  u8[15] buttons;
  f32[6] axes;
}
```

The state of every gamepad button and axis at once.

## glfwInit

```fun
pub fun glfwInit() i32;
```

## glfwTerminate

```fun
pub fun glfwTerminate();
```

## glfwWindowHint

```fun
pub fun glfwWindowHint(i32 hint, i32 value);
```

## glfwCreateWindow

```fun
pub fun glfwCreateWindow(i32 width, i32 height, str title, raw* monitor, raw* share) raw*;
```

## glfwDestroyWindow

```fun
pub fun glfwDestroyWindow(raw* window);
```

## glfwWindowShouldClose

```fun
pub fun glfwWindowShouldClose(raw* window) i32;
```

## glfwSetWindowShouldClose

```fun
pub fun glfwSetWindowShouldClose(raw* window, i32 value);
```

## glfwMakeContextCurrent

```fun
pub fun glfwMakeContextCurrent(raw* window);
```

## glfwSwapInterval

```fun
pub fun glfwSwapInterval(i32 interval);
```

## glfwSwapBuffers

```fun
pub fun glfwSwapBuffers(raw* window);
```

## glfwPollEvents

```fun
pub fun glfwPollEvents();
```

## glfwGetTime

```fun
pub fun glfwGetTime() f64;
```

## glfwGetProcAddress

```fun
pub fun glfwGetProcAddress(str name) raw*;
```

## glfwGetFramebufferSize

```fun
pub fun glfwGetFramebufferSize(raw* window, i32* width, i32* height);
```

## glfwGetWindowSize

```fun
pub fun glfwGetWindowSize(raw* window, i32* width, i32* height);
```

## glfwGetKey

```fun
pub fun glfwGetKey(raw* window, i32 key) i32;
```

## glfwGetMouseButton

```fun
pub fun glfwGetMouseButton(raw* window, i32 button) i32;
```

## glfwGetCursorPos

```fun
pub fun glfwGetCursorPos(raw* window, f64* x, f64* y);
```

## glfwSetScrollCallback

```fun
pub fun glfwSetScrollCallback(raw* window, fun(raw*, f64, f64) void callback) raw*;
```

## glfwSetCharCallback

```fun
pub fun glfwSetCharCallback(raw* window, fun(raw*, u32) void callback) raw*;
```

## glfwSetKeyCallback

```fun
pub fun glfwSetKeyCallback(raw* window, fun(raw*, i32, i32, i32, i32) void callback) raw*;
```

## glfwJoystickIsGamepad

```fun
pub fun glfwJoystickIsGamepad(i32 jid) i32;
```

## glfwGetGamepadState

```fun
pub fun glfwGetGamepadState(i32 jid, GamepadState* state) i32;
```

## glfwGetError

```fun
pub fun glfwGetError(str* description) i32;
```

## glfwInitVulkanLoader

```fun
pub fun glfwInitVulkanLoader(raw* get_instance_proc_addr);
```

Hands GLFW the Vulkan loader's `vkGetInstanceProcAddr`, so GLFW uses the
loader Whirlwind found instead of searching for one itself. Call before
`glfwInit`.

## glfwGetRequiredInstanceExtensions

```fun
pub fun glfwGetRequiredInstanceExtensions(u32* count) str*;
```

## glfwCreateWindowSurface

```fun
pub fun glfwCreateWindowSurface(raw* instance, raw* window, raw* allocator, u64* surface) i32;
```

## GLFW_TRUE

```fun
pub const i32 GLFW_TRUE = 1;
```

## GLFW_FALSE

```fun
pub const i32 GLFW_FALSE = 0;
```

## GLFW_PRESS

```fun
pub const i32 GLFW_PRESS = 1;
```

## GLFW_REPEAT

```fun
pub const i32 GLFW_REPEAT = 2;
```

## GLFW_VISIBLE

```fun
pub const i32 GLFW_VISIBLE = 0x00020004;
```

## GLFW_RESIZABLE

```fun
pub const i32 GLFW_RESIZABLE = 0x00020003;
```

## GLFW_DECORATED

```fun
pub const i32 GLFW_DECORATED = 0x00020005;
```

## GLFW_SAMPLES

```fun
pub const i32 GLFW_SAMPLES = 0x0002100D;
```

## GLFW_CLIENT_API

```fun
pub const i32 GLFW_CLIENT_API = 0x00022001;
```

## GLFW_NO_API

```fun
pub const i32 GLFW_NO_API = 0;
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
