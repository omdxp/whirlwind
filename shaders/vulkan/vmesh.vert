#version 450
#extension GL_GOOGLE_include_directive : require
// A corner of a triangle of a picked cluster, pulled from the virtual
// geometry pool: each instance of the draw is one picked cluster, each
// three vertices one of its triangles. Clusters with fewer triangles than
// the draw has room for put the rest outside the view, where they're
// dropped. Lit by the same fragment shader as any other mesh.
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
  uvec2 pick = picked[gl_InstanceIndex];
  VCluster c = clusters[pick.y];
  Instance inst = instances[pick.x];
  v_base = inst.base;
  v_emissive = inst.emissive;
  v_params = inst.params;
  if (uint(gl_VertexIndex) / 3u >= triangle_count(c)) {
    v_world = vec3(0.0);
    v_normal = vec3(0.0, 1.0, 0.0);
    v_uv = vec2(0.0);
    gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
    return;
  }
  uint at = corner_vertex(c, uint(gl_VertexIndex)) * 8u;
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
