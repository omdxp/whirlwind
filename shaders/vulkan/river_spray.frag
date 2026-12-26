#version 460
#extension GL_GOOGLE_include_directive : require
#ifdef RAY_QUERY
#extension GL_EXT_ray_query : require
#endif
// variant: RAY_QUERY
// A drop of spray, white with the sky's and the sun's light.
layout(location = 0) in vec2 v_across;
layout(location = 1) in float v_fade;
layout(location = 2) flat in vec3 v_at;

#include "frame.glsl"
#include "sky.glsl"
#include "sun_shadow.glsl"

layout(location = 0) out vec4 frag;

void main() {
  float r2 = dot(v_across, v_across);
  float a = v_fade * (1.0 - r2) * (1.0 - r2);
  if (r2 > 1.0) {
    a = 0.0;
  }
  if (a <= 0.002) {
    discard;
  }
  // Water throws most of the sun's light on ahead, so it shines against
  // the sun and is only white with it behind.
  float ahead = max(dot(normalize(v_at - frame.eye.xyz), -normalize(frame.light_dir.xyz)), 0.0);
  float sun = 0.16 + 0.6 * pow(ahead, 8.0);
  vec3 light = sky_irradiance(vec3(0.0, 1.0, 0.0)) * 0.42 + frame.light_color.rgb * sun * sun_reaches(v_at);
  frag = vec4(light, a);
}
