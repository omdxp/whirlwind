#version 450
// A mesh vertex as one cascade's shadow map sees it from the light; only
// its depth is kept.
layout(location = 0) in vec3 pos;

layout(push_constant) uniform Push {
  mat4 mvp;
} pc;

void main() {
  gl_Position = pc.mvp * vec4(pos, 1.0);
  gl_Position.z = 0.5 * (gl_Position.z + gl_Position.w);
}
