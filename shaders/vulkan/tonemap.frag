#version 450
#extension GL_GOOGLE_include_directive : require
// The world, drawn in linear light, to what the window shows: a little of
// the bloom mixed in, scaled by the exposure the frame's brightness set or
// the camera's own, darkened toward the corners as a lens does, then tone
// mapped.
layout(location = 0) in vec2 v_uv;
layout(set = 0, binding = 0) uniform sampler2D scene;
layout(set = 0, binding = 1) uniform sampler2D bloom;
layout(std430, set = 0, binding = 2) readonly buffer Exposure {
  float exposure;
  float average;
} state;
layout(location = 0) out vec4 frag;

layout(push_constant) uniform Push {
  // How much of the bloom is mixed in; the camera's exposure, or 0 for the
  // one the frame's brightness sets; and the tangent of half the view's
  // width and height, for the light falling off toward the corners, or 0
  // for none.
  float strength;
  float manual;
  float tan_x;
  float tan_y;
} pc;

#include "tonemap.glsl"

void main() {
  vec3 light = mix(max(texture(scene, v_uv).rgb, vec3(0.0)), texture(bloom, v_uv).rgb, pc.strength);
  float exposure = pc.manual > 0.0 ? pc.manual : (state.exposure > 0.0 ? state.exposure : 1.0);
  // A lens lets through less light off its axis, as the fourth power of
  // the cosine of the angle off it.
  vec2 off = (v_uv * 2.0 - 1.0) * vec2(pc.tan_x, pc.tan_y);
  float cos_sq = 1.0 / (1.0 + dot(off, off));
  frag = vec4(to_display(light * exposure * cos_sq * cos_sq), 1.0);
}
