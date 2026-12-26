#version 450
#extension GL_GOOGLE_include_directive : require
// A river's surface where its flow is simulated: a grid of quads two of the
// flow's cells wide, made from the vertex's number alone and raised to the
// water's height there.
#define RIVER_SET 2
#include "frame.glsl"
#include "river.glsl"
layout(set = 2, binding = 2) uniform sampler2D river_water;

layout(location = 0) out vec3 v_world;
layout(location = 1) out vec2 v_uv;

void main() {
  uvec2 quads = river.grid.xy / 2u;
  uint quad = uint(gl_VertexIndex) / 6u;
  uint k = uint(gl_VertexIndex) % 6u;
  uvec2 at = uvec2(quad % quads.x, quad / quads.x);
  at += uvec2(k == 2u || k == 3u || k == 5u ? 1u : 0u, k == 1u || k == 4u || k == 5u ? 1u : 0u);
  vec2 uv = vec2(at) / vec2(quads);
  float height = textureLod(river_water, uv, 0.0).x;
  vec2 p = river.region.xy + uv * vec2(river.grid.xy) * river.region.z;
  v_world = vec3(p.x, river.region.w + height, p.y);
  v_uv = vec2(-1.0);
  gl_Position = frame.view_proj * vec4(v_world, 1.0);
}
