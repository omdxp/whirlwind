#version 450
#extension GL_GOOGLE_include_directive : require
// Shades the triangle the visibility buffer holds at this pixel, once a
// pixel however many triangles were drawn there: its three vertices are
// found again by its number, placed as when drawn, and the point under the
// pixel's center found in it by perspective-correct barycentric
// coordinates, with how those change a pixel right and down, so textures
// are read at the level a drawn triangle would read them. Shaded as
// `surface.glsl` describes, at the depth it was drawn at.
#include "frame.glsl"
#include "instances.glsl"
#define VISIBILITY_READ
#include "vgeometry.glsl"
#include "sky.glsl"
#include "fog.glsl"
#include "gi.glsl"
#include "lights.glsl"
#include "surface.glsl"

layout(location = 0) out vec4 frag;

// Barycentric coordinates of a point, and how they change a pixel right
// and a pixel down.
struct Barycentrics {
  vec3 at;
  vec3 dx;
  vec3 dy;
};

// The perspective-correct barycentric coordinates of the pixel at `ndc`
// in the triangle whose corners are at clip positions `p0`, `p1` and
// `p2`, on a frame `size` pixels across whose rows run down the screen.
Barycentrics barycentrics(vec4 p0, vec4 p1, vec4 p2, vec2 ndc, vec2 size) {
  vec3 inv_w = 1.0 / vec3(p0.w, p1.w, p2.w);
  vec2 n0 = p0.xy * inv_w.x;
  vec2 n1 = p1.xy * inv_w.y;
  vec2 n2 = p2.xy * inv_w.z;
  float inv_det = 1.0 / determinant(mat2(n2 - n1, n0 - n1));
  vec3 ddx = vec3(n1.y - n2.y, n2.y - n0.y, n0.y - n1.y) * inv_det * inv_w;
  vec3 ddy = vec3(n2.x - n1.x, n0.x - n2.x, n1.x - n0.x) * inv_det * inv_w;
  float ddx_sum = dot(ddx, vec3(1.0));
  float ddy_sum = dot(ddy, vec3(1.0));
  vec2 delta = ndc - n0;
  float interp_inv_w = inv_w.x + delta.x * ddx_sum + delta.y * ddy_sum;
  float interp_w = 1.0 / interp_inv_w;
  Barycentrics b;
  b.at = interp_w * (vec3(inv_w.x, 0.0, 0.0) + delta.x * ddx + delta.y * ddy);
  // A pixel right is 2 / width across clip space; a pixel down is
  // 2 / height the other way.
  ddx *= 2.0 / size.x;
  ddx_sum *= 2.0 / size.x;
  ddy *= -2.0 / size.y;
  ddy_sum *= -2.0 / size.y;
  b.dx = (1.0 / (interp_inv_w + ddx_sum)) * (b.at * interp_inv_w + ddx) - b.at;
  b.dy = (1.0 / (interp_inv_w + ddy_sum)) * (b.at * interp_inv_w + ddy) - b.at;
  return b;
}

vec3 blend3(vec3 a, vec3 b, vec3 c, vec3 w) {
  return a * w.x + b * w.y + c * w.z;
}

vec2 blend2(vec2 a, vec2 b, vec2 c, vec3 w) {
  return a * w.x + b * w.y + c * w.z;
}

void main() {
  uvec2 pixel = uvec2(gl_FragCoord.xy);
  uvec2 word = vis[pixel.y * uint(frame.screen.x) + pixel.x];
  if (word.y == 0xFFFFFFFFu) {
    discard;
  }
  uint triangle = word.x;
  uvec2 pick;
  uvec3 vertex;
  if ((triangle & PLAIN_TRIANGLE) != 0u) {
    uint slot = (triangle & ~PLAIN_TRIANGLE) >> 7;
    uint k = (triangle & 127u) * 3u;
    pick = picked[slot];
    VCluster c = clusters[pick.y];
    vertex = uvec3(corner_vertex(c, k), corner_vertex(c, k + 1u), corner_vertex(c, k + 2u));
  } else {
    uvec3 index = uvec3(indices[triangle * 3u], indices[triangle * 3u + 1u], indices[triangle * 3u + 2u]);
    pick = picked[index.x >> PAGE_VERTEX_BITS];
    VCluster c = clusters[pick.y];
    vertex = pages[c.meta.z].y + (index & ((1u << PAGE_VERTEX_BITS) - 1u));
  }
  Instance inst = instances[pick.x];
  uvec3 at = vertex * 8u;
  vec3 world0 = (inst.model * vec4(vertices[at.x], vertices[at.x + 1u], vertices[at.x + 2u], 1.0)).xyz;
  vec3 world1 = (inst.model * vec4(vertices[at.y], vertices[at.y + 1u], vertices[at.y + 2u], 1.0)).xyz;
  vec3 world2 = (inst.model * vec4(vertices[at.z], vertices[at.z + 1u], vertices[at.z + 2u], 1.0)).xyz;
  vec2 size = frame.screen.xy;
  vec2 ndc = vec2(gl_FragCoord.x / size.x * 2.0 - 1.0, 1.0 - gl_FragCoord.y / size.y * 2.0);
  Barycentrics b = barycentrics(
    frame.view_proj * vec4(world0, 1.0),
    frame.view_proj * vec4(world1, 1.0),
    frame.view_proj * vec4(world2, 1.0),
    ndc,
    size
  );
  vec3 n0 = vec3(vertices[at.x + 3u], vertices[at.x + 4u], vertices[at.x + 5u]);
  vec3 n1 = vec3(vertices[at.y + 3u], vertices[at.y + 4u], vertices[at.y + 5u]);
  vec3 n2 = vec3(vertices[at.z + 3u], vertices[at.z + 4u], vertices[at.z + 5u]);
  vec2 uv0 = vec2(vertices[at.x + 6u], vertices[at.x + 7u]);
  vec2 uv1 = vec2(vertices[at.y + 6u], vertices[at.y + 7u]);
  vec2 uv2 = vec2(vertices[at.z + 6u], vertices[at.z + 7u]);
  Surface s;
  s.world = blend3(world0, world1, world2, b.at);
  s.normal = mat3(inst.model) * blend3(n0, n1, n2, b.at);
  s.uv = blend2(uv0, uv1, uv2, b.at);
  s.world_dx = blend3(world0, world1, world2, b.dx);
  s.world_dy = blend3(world0, world1, world2, b.dy);
  s.uv_dx = blend2(uv0, uv1, uv2, b.dx);
  s.uv_dy = blend2(uv0, uv1, uv2, b.dy);
  s.base = inst.base;
  s.emissive = inst.emissive;
  s.params = inst.params;
  s.pixel = gl_FragCoord.xy;
  frag = shade_surface(s);
  gl_FragDepth = uintBitsToFloat(word.y);
}
