#version 450
#extension GL_GOOGLE_include_directive : require
// The sky behind the world, tone mapped as the world is.
layout(location = 0) in vec2 v_ndc;

#include "frame.glsl"
#include "sky.glsl"
#include "tonemap.glsl"

layout(location = 0) out vec4 frag;

void main() {
  vec4 far = frame.inv_view_proj * vec4(v_ndc, 1.0, 1.0);
  vec3 d = normalize(far.xyz / far.w - frame.eye.xyz);
  frag = vec4(to_display(sky_color(d)), 1.0);
}
