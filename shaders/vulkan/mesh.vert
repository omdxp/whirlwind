#version 450
#extension GL_GOOGLE_include_directive : require
// A mesh vertex placed in the world by its instance's model matrix and
// seen through the frame's camera.
layout(location = 0) in vec3 pos;
layout(location = 1) in vec3 normal;
layout(location = 2) in vec2 uv;

#include "frame.glsl"

#include "instances.glsl"

layout(location = 0) out vec3 v_world;
layout(location = 1) out vec3 v_normal;
layout(location = 2) out vec2 v_uv;
layout(location = 3) flat out vec4 v_base;
layout(location = 4) flat out vec4 v_emissive;
layout(location = 5) flat out vec4 v_params;

void main() {
  Instance inst = instances[gl_InstanceIndex];
  vec4 world = inst.model * vec4(pos, 1.0);
  v_world = world.xyz;
  v_normal = mat3(inst.model) * normal;
  v_base = inst.base;
  v_emissive = inst.emissive;
  v_params = inst.params;
  v_uv = uv;
  gl_Position = frame.view_proj * world;
  // The camera's projection maps depth to -1..1 as OpenGL does; Vulkan
  // keeps 0..1.
  gl_Position.z = 0.5 * (gl_Position.z + gl_Position.w);
}
