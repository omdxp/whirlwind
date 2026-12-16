#version 450
#extension GL_GOOGLE_include_directive : require
// A vertex of the sea, already in the world where `ocean_grid.comp` put it.
layout(location = 0) in vec3 pos;
layout(location = 1) in vec3 normal;
layout(location = 2) in vec2 uv;

#include "frame.glsl"

layout(location = 0) out vec3 v_world;
layout(location = 1) out vec2 v_uv;

void main() {
  v_world = pos;
  v_uv = uv;
  gl_Position = frame.view_proj * vec4(pos, 1.0);
}
