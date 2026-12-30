<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.gl.gl

The OpenGL 3.3 core functions Whirlwind uses, loaded at run time. Every
platform hands out OpenGL entry points as addresses once a context is
current, so each one is looked up by name and kept as a function value.

## GL_COLOR_BUFFER_BIT

```fun
pub const u32 GL_COLOR_BUFFER_BIT = 0x00004000;
```

## GL_DEPTH_BUFFER_BIT

```fun
pub const u32 GL_DEPTH_BUFFER_BIT = 0x00000100;
```

## GL_TRIANGLES

```fun
pub const u32 GL_TRIANGLES      = 0x0004;
```

## GL_BLEND

```fun
pub const u32 GL_BLEND          = 0x0BE2;
```

## GL_DEPTH_TEST

```fun
pub const u32 GL_DEPTH_TEST     = 0x0B71;
```

## GL_CULL_FACE

```fun
pub const u32 GL_CULL_FACE      = 0x0B44;
```

## GL_SCISSOR_TEST

```fun
pub const u32 GL_SCISSOR_TEST   = 0x0C11;
```

## GL_SRC_ALPHA

```fun
pub const u32 GL_SRC_ALPHA      = 0x0302;
```

## GL_ONE_MINUS_SRC_ALPHA

```fun
pub const u32 GL_ONE_MINUS_SRC_ALPHA = 0x0303;
```

## GL_ONE

```fun
pub const u32 GL_ONE            = 1;
```

## GL_ARRAY_BUFFER

```fun
pub const u32 GL_ARRAY_BUFFER   = 0x8892;
```

## GL_ELEMENT_ARRAY_BUFFER

```fun
pub const u32 GL_ELEMENT_ARRAY_BUFFER = 0x8893;
```

## GL_STATIC_DRAW

```fun
pub const u32 GL_STATIC_DRAW    = 0x88E4;
```

## GL_DYNAMIC_DRAW

```fun
pub const u32 GL_DYNAMIC_DRAW   = 0x88E8;
```

## GL_STREAM_DRAW

```fun
pub const u32 GL_STREAM_DRAW    = 0x88E0;
```

## GL_FLOAT

```fun
pub const u32 GL_FLOAT          = 0x1406;
```

## GL_UNSIGNED_BYTE

```fun
pub const u32 GL_UNSIGNED_BYTE  = 0x1401;
```

## GL_UNSIGNED_SHORT

```fun
pub const u32 GL_UNSIGNED_SHORT = 0x1403;
```

## GL_UNSIGNED_INT

```fun
pub const u32 GL_UNSIGNED_INT   = 0x1405;
```

## GL_VERTEX_SHADER

```fun
pub const u32 GL_VERTEX_SHADER  = 0x8B31;
```

## GL_FRAGMENT_SHADER

```fun
pub const u32 GL_FRAGMENT_SHADER = 0x8B30;
```

## GL_COMPILE_STATUS

```fun
pub const u32 GL_COMPILE_STATUS = 0x8B81;
```

## GL_LINK_STATUS

```fun
pub const u32 GL_LINK_STATUS    = 0x8B82;
```

## GL_INFO_LOG_LENGTH

```fun
pub const u32 GL_INFO_LOG_LENGTH = 0x8B84;
```

## GL_TEXTURE_2D

```fun
pub const u32 GL_TEXTURE_2D     = 0x0DE1;
```

## GL_TEXTURE0

```fun
pub const u32 GL_TEXTURE0       = 0x84C0;
```

## GL_TEXTURE_MIN_FILTER

```fun
pub const u32 GL_TEXTURE_MIN_FILTER = 0x2801;
```

## GL_TEXTURE_MAG_FILTER

```fun
pub const u32 GL_TEXTURE_MAG_FILTER = 0x2800;
```

## GL_TEXTURE_WRAP_S

```fun
pub const u32 GL_TEXTURE_WRAP_S = 0x2802;
```

## GL_TEXTURE_WRAP_T

```fun
pub const u32 GL_TEXTURE_WRAP_T = 0x2803;
```

## GL_NEAREST

```fun
pub const i32 GL_NEAREST        = 0x2600;
```

## GL_LINEAR

```fun
pub const i32 GL_LINEAR         = 0x2601;
```

## GL_CLAMP_TO_EDGE

```fun
pub const i32 GL_CLAMP_TO_EDGE  = 0x812F;
```

## GL_RGBA

```fun
pub const u32 GL_RGBA           = 0x1908;
```

## GL_RGBA8

```fun
pub const i32 GL_RGBA8          = 0x8058;
```

## GL_UNPACK_ALIGNMENT

```fun
pub const u32 GL_UNPACK_ALIGNMENT = 0x0CF5;
```

## GL_PACK_ALIGNMENT

```fun
pub const u32 GL_PACK_ALIGNMENT = 0x0D05;
```

## GL_VERSION

```fun
pub const u32 GL_VERSION        = 0x1F02;
```

## GL_RENDERER

```fun
pub const u32 GL_RENDERER       = 0x1F01;
```

## GL_NO_ERROR

```fun
pub const u32 GL_NO_ERROR       = 0;
```

## GL

```fun
pub compound GL {
  fun(i32, i32, i32, i32) void   Viewport;
  fun(f32, f32, f32, f32) void   ClearColor;
  fun(u32) void                  Clear;
  fun(u32) void                  Enable;
  fun(u32) void                  Disable;
  fun(u32, u32) void             BlendFunc;
  fun(i32, i32, i32, i32) void   Scissor;
  fun() u32                      GetError;
  fun(u32) str                   GetString;
  fun(u32, i32) void             PixelStorei;
  fun(i32, i32, i32, i32, u32, u32, raw*) void ReadPixels;
  fun(u32) u32                   CreateShader;
  fun(u32, i32, str*, i32*) void ShaderSource;
  fun(u32) void                  CompileShader;
  fun(u32, u32, i32*) void       GetShaderiv;
  fun(u32, i32, i32*, u8*) void  GetShaderInfoLog;
  fun(u32) void                  DeleteShader;
  fun() u32                      CreateProgram;
  fun(u32, u32) void             AttachShader;
  fun(u32) void                  LinkProgram;
  fun(u32, u32, i32*) void       GetProgramiv;
  fun(u32, i32, i32*, u8*) void  GetProgramInfoLog;
  fun(u32) void                  DeleteProgram;
  fun(u32) void                  UseProgram;
  fun(u32, str) i32              GetUniformLocation;
  fun(i32, i32, u8, f32*) void   UniformMatrix4fv;
  fun(i32, i32) void             Uniform1i;
  fun(i32, f32, f32, f32, f32) void Uniform4f;
  fun(i32, u32*) void            GenVertexArrays;
  fun(u32) void                  BindVertexArray;
  fun(i32, u32*) void            DeleteVertexArrays;
  fun(i32, u32*) void            GenBuffers;
  fun(u32, u32) void             BindBuffer;
  fun(u32, i64, raw*, u32) void  BufferData;
  fun(u32, i64, i64, raw*) void  BufferSubData;
  fun(i32, u32*) void            DeleteBuffers;
  fun(u32, i32, u32, u8, i32, raw*) void VertexAttribPointer;
  fun(u32) void                  EnableVertexAttribArray;
  fun(u32, i32, i32) void        DrawArrays;
  fun(u32, i32, u32, raw*) void  DrawElements;
  fun(i32, u32*) void            GenTextures;
  fun(u32, u32) void             BindTexture;
  fun(u32, i32, i32, i32, i32, i32, u32, u32, raw*) void TexImage2D;
  fun(u32, u32, i32) void        TexParameteri;
  fun(i32, u32*) void            DeleteTextures;
  fun(u32) void                  ActiveTexture;
}
```

The loaded entry points, named as OpenGL names them without the `gl`.

## gl_load

```fun
pub fun gl_load(GL* gl) num
```

Looks up every entry point in `GL` for the context current on this thread.
Returns how many were missing, so 0 means the context can run Whirlwind.
