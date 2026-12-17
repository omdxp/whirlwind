#version 450
#extension GL_GOOGLE_include_directive : require
// The sky behind the world, in linear light as the world is; without the
// sun's disk when captured for the light probes, the sun's light reaching
// what they light by its own way. Clouds come from `clouds_view.comp`,
// marched at half the frame's size, blended up between the four nearest,
// except in probe captures, which take the sky table's.
layout(location = 0) in vec2 v_ndc;

#include "frame.glsl"
#include "sky.glsl"

layout(std430, set = 0, binding = 13) readonly buffer CloudView {
  vec4 cloud_view[];
};

layout(location = 0) out vec4 frag;

void main() {
  vec4 far = frame.inv_view_proj * vec4(v_ndc, 1.0, 1.0);
  vec3 d = normalize(far.xyz / far.w - frame.eye.xyz);
  if (frame.light_info.y != 0u) {
    // Seen from the probe, which the capture's frame keeps apart from the
    // camera's eye.
    d = normalize(far.xyz / far.w - frame.gi_params.yzw);
    frag = vec4(sky_light(d), 1.0);
    return;
  }
  if (!clouds_on() || d.y < 0.0) {
    frag = vec4(sky_color(d), 1.0);
    return;
  }
  // The clouds' texels are half the frame's size, rounded up.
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
  uint n = size.x * size.y;
  float through = mix(mix(cloud_view[n + i00].x, cloud_view[n + i10].x, f.x), mix(cloud_view[n + i01].x, cloud_view[n + i11].x, f.x), f.y);
  frag = vec4(clear_sky_light(d) * seen.a + seen.rgb + sun_disk(d) * through, 1.0);
}
