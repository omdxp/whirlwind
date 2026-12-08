#version 450
#extension GL_GOOGLE_include_directive : require
// A corner of a picked cluster's triangle drawn into the visibility buffer
// from the expanded index list, without an index buffer: each vertex reads
// its own index from the list, so three vertices in a row are a triangle
// and its number is the first one's index over three. Placed as
// `vmesh_indexed.vert` places it.
#include "frame.glsl"
#include "instances.glsl"
#include "vgeometry.glsl"

layout(location = 0) flat out uint v_triangle;

void main() {
  v_triangle = uint(gl_VertexIndex) / 3u;
  uint index = indices[gl_VertexIndex];
  uvec2 pick = picked[index >> PAGE_VERTEX_BITS];
  VCluster c = clusters[pick.y];
  uint at = (pages[c.meta.z].y + (index & ((1u << PAGE_VERTEX_BITS) - 1u))) * 8u;
  vec3 pos = vec3(vertices[at], vertices[at + 1u], vertices[at + 2u]);
  gl_Position = frame.view_proj * instances[pick.x].model * vec4(pos, 1.0);
}
