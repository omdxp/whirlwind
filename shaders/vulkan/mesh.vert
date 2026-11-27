#version 450
// A mesh vertex placed in the world by the draw's model matrix and seen
// through the frame's camera.
layout(location = 0) in vec3 pos;
layout(location = 1) in vec3 normal;
layout(location = 2) in vec2 uv;

layout(set = 0, binding = 0) uniform Frame {
  mat4 view_proj;
  vec4 eye;
  vec4 light_dir;
  vec4 light_color;
  vec4 ambient;
  // Each shadow cascade's view from the light, where each ends along the
  // camera's view, and which way the camera looks.
  mat4 light_vp[3];
  vec4 cascade_ends;
  vec4 view_dir;
} frame;

layout(push_constant) uniform Push {
  mat4 model;
  vec4 base;
  vec4 emissive;
  vec4 params;
} pc;

layout(location = 0) out vec3 v_world;
layout(location = 1) out vec3 v_normal;
layout(location = 2) out vec2 v_uv;

void main() {
  vec4 world = pc.model * vec4(pos, 1.0);
  v_world = world.xyz;
  v_normal = mat3(pc.model) * normal;
  v_uv = uv;
  gl_Position = frame.view_proj * world;
  // The camera's projection maps depth to -1..1 as OpenGL does; Vulkan
  // keeps 0..1.
  gl_Position.z = 0.5 * (gl_Position.z + gl_Position.w);
}
