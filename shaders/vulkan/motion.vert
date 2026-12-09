#version 450
#extension GL_GOOGLE_include_directive : require
// A vertex of a copy that moved since the last frame, placed exactly as
// `mesh.vert` placed it, and where it was then: through last frame's
// model matrix and camera, from where the vertex itself was, which for a
// skinned mesh is last frame's pose.
layout(location = 0) in vec3 pos;
layout(location = 1) in vec3 was_pos;

#include "frame.glsl"

invariant gl_Position;

layout(push_constant) uniform Push {
  mat4 model;
  mat4 prev_model;
} pc;

layout(location = 0) out vec4 v_was;

void main() {
  vec4 world = pc.model * vec4(pos, 1.0);
  gl_Position = frame.view_proj * world;
  v_was = frame.prev_view_proj * (pc.prev_model * vec4(was_pos, 1.0));
}
