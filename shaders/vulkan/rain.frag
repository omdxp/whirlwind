#version 450
#extension GL_GOOGLE_include_directive : require
// A streak of rain, added over what's behind it: a drop catching the sky's
// light, fading toward its tail.
layout(location = 0) in float v_fade;

#include "frame.glsl"
#include "sky.glsl"

layout(location = 0) out vec4 frag;

void main() {
  vec3 light = sky_irradiance(vec3(0.0, 1.0, 0.0)) * 0.35 * frame.weather.x;
  frag = vec4(light * v_fade, 1.0);
}
