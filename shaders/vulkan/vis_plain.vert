#version 450
#extension GL_GOOGLE_include_directive : require
// A corner of a triangle of a picked cluster drawn into the visibility
// buffer the plain way, an instance a cluster, placed as `vmesh.vert`
// places it. Its triangle is named by the cluster's slot and its number
// in the cluster, three vertices each.
#include "frame.glsl"
#include "instances.glsl"
#include "vgeometry.glsl"

layout(location = 0) flat out uint v_triangle;

void main() {
  uvec2 pick = picked[gl_InstanceIndex];
  VCluster c = clusters[pick.y];
  v_triangle = PLAIN_TRIANGLE | (uint(gl_InstanceIndex) << 7) | (uint(gl_VertexIndex) / 3u);
  if (uint(gl_VertexIndex) / 3u >= triangle_count(c)) {
    gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
    return;
  }
  uint at = corner_vertex(c, uint(gl_VertexIndex)) * 8u;
  vec3 pos = vec3(vertices[at], vertices[at + 1u], vertices[at + 2u]);
  gl_Position = frame.view_proj * instances[pick.x].model * vec4(pos, 1.0);
}
