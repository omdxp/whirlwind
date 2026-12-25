#version 450
#extension GL_GOOGLE_include_directive : require
// The clouds over everything drawn, seen from above their base: all the
// world is below them then, so whatever a downward ray meets lies behind
// them. Takes `clouds_view.comp`'s texels as the sky does, giving their
// light and how much of what's behind shows through.
layout(location = 0) in vec2 v_ndc;

#include "frame.glsl"
#include "sky.glsl"

layout(std430, set = 0, binding = 13) readonly buffer CloudView {
  vec4 cloud_view[];
};

layout(location = 0) out vec4 frag;

// Where the clouds' layer starts, as `clouds.glsl` has it.
const float CLOUDS_FROM_KM = 1.5;

void main() {
  vec4 far = frame.inv_view_proj * vec4(v_ndc, 1.0, 1.0);
  vec3 d = normalize(far.xyz / far.w - frame.eye.xyz);
  if (!clouds_on() || d.y >= 0.0 || frame.eye.y < CLOUDS_FROM_KM * 1000.0 || frame.light_info.y != 0u) {
    discard;
  }
  uvec2 size = (uvec2(frame.screen.xy) + 1u) / 2u;
  vec2 p = clamp(gl_FragCoord.xy * 0.5 - 0.5, vec2(0.0), vec2(size) - 1.0);
  uvec2 a = uvec2(floor(p));
  uvec2 b = min(a + 1u, size - 1u);
  vec2 f = p - vec2(a);
  uint i00 = a.y * size.x + a.x;
  uint i10 = a.y * size.x + b.x;
  uint i01 = b.y * size.x + a.x;
  uint i11 = b.y * size.x + b.x;
  vec4 seen = mix(mix(cloud_view[i00], cloud_view[i10], f.x), mix(cloud_view[i01], cloud_view[i11], f.x), f.y);
  frag = vec4(seen.rgb, seen.a);
  // In front of everything, for the depth test the sky's pipeline makes.
  gl_FragDepth = 0.0;
}
