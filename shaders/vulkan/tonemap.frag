#version 450
#extension GL_GOOGLE_include_directive : require
// The world, drawn in linear light, to what the window shows: a little of
// the bloom mixed in, scaled by the exposure the frame's brightness set,
// then tone mapped.
layout(location = 0) in vec2 v_uv;
layout(set = 0, binding = 0) uniform sampler2D scene;
layout(set = 0, binding = 1) uniform sampler2D bloom;
layout(std430, set = 0, binding = 2) readonly buffer Exposure {
  float exposure;
  float average;
} state;
layout(location = 0) out vec4 frag;

layout(push_constant) uniform Push {
  // How much of the bloom is mixed in.
  float strength;
} pc;

#include "tonemap.glsl"

void main() {
  vec3 light = mix(max(texture(scene, v_uv).rgb, vec3(0.0)), texture(bloom, v_uv).rgb, pc.strength);
  float exposure = state.exposure > 0.0 ? state.exposure : 1.0;
  frag = vec4(to_display(light * exposure), 1.0);
}
