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

// A number from 0 to 1 for each cell of a grid, by the PCG hash, after
// Jarzynski and Olano, "Hash Functions for GPU Rendering" (2020).
vec3 star_hash(uvec3 v) {
  v = v * 1664525u + 1013904223u;
  v.x += v.y * v.z;
  v.y += v.z * v.x;
  v.z += v.x * v.y;
  v ^= v >> 16u;
  v.x += v.y * v.z;
  v.y += v.z * v.x;
  v.z += v.x * v.y;
  return vec3(v) / 4294967295.0;
}

// The stars along `d`: few bright and many faint, a little blue or gold,
// thicker along a band across the sky, dimmed low by the air; `pixel` how
// far apart two pixels see, in radians.
vec3 stars(vec3 d, float pixel) {
  float out_now = clamp(frame.atmosphere.w - 1.0, 0.0, 1.0);
  if (out_now <= 0.0 || d.y <= 0.0) {
    return vec3(0.0);
  }
  // Cells on the faces of a cube round the eye.
  vec3 a = abs(d);
  uint face = a.x > a.y && a.x > a.z ? 0u : (a.y > a.z ? 1u : 2u);
  vec3 q = face == 0u ? vec3(d.yz, d.x) : (face == 1u ? vec3(d.xz, d.y) : vec3(d.xy, d.z));
  vec2 p = (q.xy / abs(q.z) + 2.0) * 75.0;
  vec3 own = star_hash(uvec3(uvec2(p), face * 2u + uint(q.z > 0.0)));
  float band = exp(-14.0 * pow(dot(d, normalize(vec3(0.55, 0.35, -0.76))), 2.0));
  float bright = own.z;
  if (fract(bright * 57.0) > 0.16 + 0.34 * band) {
    return vec3(0.0);
  }
  float off = length((fract(p) - 0.2 - 0.6 * own.xy) / 75.0);
  // No smaller than a pixel, and as bright whatever that makes it.
  float wide = max(0.0011, 0.9 * pixel);
  float glow = exp(-off * off / (wide * wide) * 2.5);
  vec3 tint = mix(vec3(0.75, 0.86, 1.0), vec3(1.0, 0.86, 0.68), own.x);
  return tint * glow * (0.02 + 0.5 * pow(bright, 9.0)) * out_now * smoothstep(0.0, 0.3, d.y);
}

void main() {
  vec4 far = frame.inv_view_proj * vec4(v_ndc, 1.0, 1.0);
  vec3 d = normalize(far.xyz / far.w - frame.eye.xyz);
  float pixel = length(dFdx(d));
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
  frag = vec4((clear_sky_light(d) + stars(d, pixel)) * seen.a + seen.rgb + sun_disk(d) * through, 1.0);
}
