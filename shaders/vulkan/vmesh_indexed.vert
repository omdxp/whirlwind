#version 450
#extension GL_GOOGLE_include_directive : require
// A vertex of a picked cluster, drawn from an expanded index list: the
// index is the cluster's slot among the picked, then the vertex's number
// in its page, so a vertex its triangles share is shaded once. Lit by the
// same fragment shader as any other mesh.
#include "frame.glsl"
#include "instances.glsl"
#include "vgeometry.glsl"

layout(location = 0) out vec3 v_world;
layout(location = 1) out vec3 v_normal;
layout(location = 2) out vec2 v_uv;
layout(location = 3) flat out vec4 v_base;
layout(location = 4) flat out vec4 v_emissive;
layout(location = 5) flat out vec4 v_params;

void main() {
  uint index = uint(gl_VertexIndex);
  uvec2 pick = picked[index >> PAGE_VERTEX_BITS];
  VCluster c = clusters[pick.y];
  Instance inst = instances[pick.x];
  v_base = inst.base;
  v_emissive = inst.emissive;
  v_params = inst.params;
  uint at = (pages[c.meta.z].y + (index & ((1u << PAGE_VERTEX_BITS) - 1u))) * 8u;
  vec3 pos = vec3(vertices[at], vertices[at + 1u], vertices[at + 2u]);
  vec3 normal = vec3(vertices[at + 3u], vertices[at + 4u], vertices[at + 5u]);
  vec4 world = inst.model * vec4(pos, 1.0);
  v_world = world.xyz;
  v_normal = mat3(inst.model) * normal;
  v_uv = vec2(vertices[at + 6u], vertices[at + 7u]);
  gl_Position = frame.view_proj * world;
  // The camera's projection maps depth to -1..1 as OpenGL does; Vulkan
  // keeps 0..1.
  gl_Position.z = 0.5 * (gl_Position.z + gl_Position.w);
}
