#version 450
#extension GL_GOOGLE_include_directive : require
// The sky behind the world, in linear light as the world is; without the
// sun's disk when captured for the light probes, the sun's light reaching
// what they light by its own way.
layout(location = 0) in vec2 v_ndc;

#include "frame.glsl"
#include "sky.glsl"

layout(location = 0) out vec4 frag;

void main() {
  vec4 far = frame.inv_view_proj * vec4(v_ndc, 1.0, 1.0);
  vec3 d = normalize(far.xyz / far.w - frame.eye.xyz);
  frag = vec4(frame.light_info.y != 0u ? sky_light(d) : sky_color(d), 1.0);
}
