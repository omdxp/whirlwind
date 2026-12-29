#version 460
#extension GL_GOOGLE_include_directive : require
#ifdef RAY_QUERY
#extension GL_EXT_ray_query : require
#extension GL_EXT_nonuniform_qualifier : require
#extension GL_EXT_buffer_reference : require
#extension GL_EXT_buffer_reference_uvec2 : require
#endif
// variant: RAY_QUERY
// Shades the triangle the visibility buffer holds at this pixel, once a
// pixel however many triangles were drawn there: its three vertices are
// found again by its number, placed as when drawn, and the point under the
// pixel's center found in it by perspective-correct barycentric
// coordinates, with how those change a pixel right and down, so textures
// are read at the level a drawn triangle would read them. Shaded as
// `surface.glsl` describes, at the depth it was drawn at, its textures
// read as virtual meshes' layers.
#define LAYERED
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

// The signed area of the parallelogram `a` and `b` span.
float cross2(vec2 a, vec2 b) {
  return a.x * b.y - a.y * b.x;
}

// The barycentric coordinates of the point at `ndc` in the triangle whose
// corners are at clip positions `p0`, `p1` and `p2`: each corner's share
// of the screen-space triangle's area, the edge across from it against
// the point, divided by that corner's distance and normalized, which
// undoes the projection's divide.
vec3 barycentric_at(vec4 p0, vec4 p1, vec4 p2, vec2 ndc) {
  vec2 s0 = p0.xy / p0.w;
  vec2 s1 = p1.xy / p1.w;
  vec2 s2 = p2.xy / p2.w;
  vec3 screen = vec3(cross2(s1 - ndc, s2 - ndc), cross2(s2 - ndc, s0 - ndc), cross2(s0 - ndc, s1 - ndc));
  vec3 world = screen / vec3(p0.w, p1.w, p2.w);
  return world / (world.x + world.y + world.z);
}

// The barycentric coordinates of the pixel at `ndc` in that triangle, on
// a frame `size` pixels across whose rows run down the screen, and how
// they change to the pixel right of it and the one below, found there.
Barycentrics barycentrics(vec4 p0, vec4 p1, vec4 p2, vec2 ndc, vec2 size) {
  Barycentrics b;
  b.at = barycentric_at(p0, p1, p2, ndc);
  b.dx = barycentric_at(p0, p1, p2, ndc + vec2(2.0 / size.x, 0.0)) - b.at;
  b.dy = barycentric_at(p0, p1, p2, ndc - vec2(0.0, 2.0 / size.y)) - b.at;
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
  s.look = inst.look;
  s.pixel = gl_FragCoord.xy;
#ifdef RAY_QUERY
  drawn_off = clusters[pick.y].errors.x * max(length(inst.model[0].xyz), max(length(inst.model[1].xyz), length(inst.model[2].xyz)));
#endif
  frag = shade_surface(s);
  gl_FragDepth = uintBitsToFloat(word.y);
}
