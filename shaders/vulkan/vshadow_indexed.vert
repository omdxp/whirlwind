#version 450
#extension GL_GOOGLE_include_directive : require
// A vertex of a cluster a shadow cascade picked, drawn from an expanded
// index list as `vmesh_indexed.vert` does, as the cascade sees it from the
// light; only its depth is kept. The cascade's view is pushed.
#include "frame.glsl"
#include "instances.glsl"
#include "vgeometry.glsl"

layout(push_constant) uniform Push {
  mat4 light_vp;
} pc;

void main() {
  uint index = uint(gl_VertexIndex);
  uvec2 pick = picked[index >> PAGE_VERTEX_BITS];
  VCluster c = clusters[pick.y];
  uint at = (pages[c.meta.z].y + (index & ((1u << PAGE_VERTEX_BITS) - 1u))) * 8u;
  vec3 pos = vec3(vertices[at], vertices[at + 1u], vertices[at + 2u]);
  gl_Position = pc.light_vp * instances[pick.x].model * vec4(pos, 1.0);
  // The light's projection maps depth to 0..1; halved toward the middle,
  // a caster between the light and the cascade's near plane still casts
  // rather than being clipped. Shading reads it back the same way.
  gl_Position.z = 0.5 * (gl_Position.z + gl_Position.w);
}
