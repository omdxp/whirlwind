#version 450
#extension GL_GOOGLE_include_directive : require
// The part of the window a map in relief is drawn over, `v_at` running from
// -1 to 1 across it, up being up.
#include "relief.glsl"
layout(location = 0) out vec2 v_at;
void main() {
  vec2 corner = vec2(
    gl_VertexIndex == 1 || gl_VertexIndex == 2 || gl_VertexIndex == 4 ? 1.0 : 0.0,
    gl_VertexIndex == 2 || gl_VertexIndex == 4 || gl_VertexIndex == 5 ? 1.0 : 0.0
  );
  v_at = corner * 2.0 - 1.0;
  gl_Position = vec4(mix(push.box.xy, push.box.zw, corner), 0.0, 1.0);
}
