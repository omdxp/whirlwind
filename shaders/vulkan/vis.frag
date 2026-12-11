#version 460
#extension GL_GOOGLE_include_directive : require
#ifdef MESH
#extension GL_EXT_mesh_shader : require
#endif
// variant: MESH
#extension GL_EXT_shader_explicit_arithmetic_types_int64 : require
#extension GL_EXT_shader_atomic_int64 : require
// Keeps the nearest triangle at each pixel in the visibility buffer: its
// depth above its number, so the smallest word is the nearest. Depth is
// tested and written first, so only what's in front so far gets here.
// The triangle's number comes from its first vertex or, drawn by mesh
// shaders, from the triangle itself.
layout(early_fragment_tests) in;

#include "frame.glsl"
#define VISIBILITY_WRITE
#include "vgeometry.glsl"

#ifdef MESH
layout(location = 0) perprimitiveEXT flat in uint v_triangle;
#else
layout(location = 0) flat in uint v_triangle;
#endif

void main() {
  uvec2 pixel = uvec2(gl_FragCoord.xy);
  uint at = pixel.y * uint(frame.screen.x) + pixel.x;
  atomicMin(vis[at], (uint64_t(floatBitsToUint(gl_FragCoord.z)) << 32) | uint64_t(v_triangle));
}
