<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.gl.shader

Compiling and linking GLSL programs, with the driver's own error text
when one fails.

## compile_program

```fun
pub fun compile_program(GL* gl, str vertex, str fragment) Result<u32, str>
```

Compiles `vertex` and `fragment` GLSL and links them into a program.
