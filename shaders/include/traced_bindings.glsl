// What rays read of the surfaces they meet: each instance's surface, as
// `traced.glsl` lays it out, every material's textures, and its vertices
// and indices through their device addresses.
//
// Include with RAY_QUERY; the shader enables GL_EXT_buffer_reference and
// its uvec2 form, and GL_EXT_nonuniform_qualifier.
#ifndef TRACED_BINDINGS_GLSL
#define TRACED_BINDINGS_GLSL

#include "traced.glsl"

layout(std430, set = 0, binding = 9) readonly buffer TracedSurfaces {
  TracedSurface traced_surfaces[];
};

// Every material's textures, as the path tracer reads them.
layout(set = 0, binding = 14) uniform sampler2D ray_textures[TRACED_TEXTURES];

layout(buffer_reference, std430, buffer_reference_align = 4) readonly buffer ReflectFloats {
  float v[];
};

layout(buffer_reference, std430, buffer_reference_align = 4) readonly buffer ReflectIndices {
  uint i[];
};

vec3 reflect_vertex(ReflectFloats vertices, uint v) {
  return vec3(vertices.v[v * 8u], vertices.v[v * 8u + 1u], vertices.v[v * 8u + 2u]);
}

vec2 reflect_uv(ReflectFloats vertices, uint v) {
  return vec2(vertices.v[v * 8u + 6u], vertices.v[v * 8u + 7u]);
}

#endif
