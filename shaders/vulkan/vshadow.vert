#version 450
#extension GL_GOOGLE_include_directive : require
// A corner of a triangle of a cluster a shadow cascade picked, pulled
// from the virtual geometry pool as `vmesh.vert` does, as the cascade sees
// it from the light; only its depth is kept. The cascade's view is pushed.
#include "frame.glsl"
#include "instances.glsl"
#include "vgeometry.glsl"

layout(push_constant) uniform Push {
  mat4 light_vp;
} pc;

void main() {
  uvec2 pick = picked[gl_InstanceIndex];
  VCluster c = clusters[pick.y];
  if (uint(gl_VertexIndex) / 3u >= triangle_count(c)) {
    gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
    return;
  }
  uint at = corner_vertex(c, uint(gl_VertexIndex)) * 8u;
  vec3 pos = vec3(vertices[at], vertices[at + 1u], vertices[at + 2u]);
  gl_Position = pc.light_vp * instances[pick.x].model * vec4(pos, 1.0);
  // The light's projection maps depth to 0..1; halved toward the middle,
  // a caster between the light and the cascade's near plane still casts
  // rather than being clipped. Shading reads it back the same way.
  gl_Position.z = 0.5 * (gl_Position.z + gl_Position.w);
}
