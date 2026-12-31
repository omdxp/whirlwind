#version 460
#extension GL_GOOGLE_include_directive : require
#ifdef RAY_QUERY
#extension GL_EXT_ray_query : require
#endif
// variant: RAY_QUERY
// What comes down out of the sky, as `fall.vert` places it: a drop, a clear
// ball showing the sky and lamps behind it upside down; a flake of snow,
// bright against the sun; or a leaf, lit from both its sides. Its light in
// colour, and in alpha how much of what's behind it gets by.
layout(location = 0) in vec2 v_across;
layout(location = 1) flat in vec4 v_color;
layout(location = 2) flat in vec3 v_at;
layout(location = 3) flat in vec4 v_facing;

#include "frame.glsl"
#include "sky.glsl"
#include "sun_shadow.glsl"
#include "lights.glsl"

layout(location = 0) out vec4 frag;

// How much of the sky's light reaches a leaf or a petal, falling as it does
// from under a tree's crown.
const float UNDER_TREES = 0.45;

// The light of the lamps by `v_at`, more of it the more it goes on toward
// the eye along `toward` by `forward`.
vec3 lamps(vec3 toward, float forward) {
  // Found by where it is rather than by the pixel: the picture it's drawn
  // over may be larger than the world was.
  vec4 on = frame.view_proj * vec4(v_at, 1.0);
  vec2 uv = clamp(vec2(on.x, -on.y) / on.w * 0.5 + 0.5, 0.0, 1.0);
  uvec2 tile = min(uvec2(uv * vec2(CLUSTERS_X, CLUSTERS_Y)), uvec2(CLUSTERS_X - 1u, CLUSTERS_Y - 1u));
  uint cluster = (cluster_slice(dot(v_at - frame.eye.xyz, frame.view_dir.xyz)) * CLUSTERS_Y + tile.y) * CLUSTERS_X + tile.x;
  uint listed = frame.light_info.x > 0u ? cluster_counts[cluster] : 0u;
  vec3 sum = vec3(0.0);
  for (uint i = 0u; i < min(listed, 12u); i++) {
    PointLight light = lights[cluster_lights[cluster * CLUSTER_LIGHTS + i]];
    vec3 to = light.pos_range.xyz - v_at;
    float d2 = dot(to, to);
    float range = light.pos_range.w;
    float fade = clamp(1.0 - (d2 * d2) / (range * range * range * range), 0.0, 1.0);
    float through = pow(max(dot(-toward, to * inversesqrt(max(d2, 1e-4))), 0.0), 6.0);
    sum += light.color.rgb * fade * fade / (d2 + 1.0) * (0.2 + forward * through);
  }
  return sum;
}

void main() {
  int kind = int(v_facing.w + 0.5);
  vec3 toward = normalize(frame.eye.xyz - v_at);
  vec3 sun = -normalize(frame.light_dir.xyz);
  float into = max(dot(-toward, sun), 0.0);
  float r = length(v_across);
  float hides = v_color.a;
  vec3 light;
  if (kind >= 5) {
    // A leaf, or a petal: pointed at both ends.
    float along = v_across.x;
    float wide = kind == 5 ? 0.86 * (1.0 - along * along) : sqrt(max(1.0 - along * along, 0.0)) * (0.7 + 0.3 * along);
    // Its edge covers part of a pixel, softly, or against something dark
    // it's a hard white speck.
    float over = wide - abs(v_across.y);
    hides *= smoothstep(-0.5, 0.5, over / max(fwidth(over), 1e-4));
    vec3 n = normalize(v_facing.xyz);
    vec3 face = dot(n, toward) < 0.0 ? -n : n;
    float nl = dot(face, sun);
    float lit = max(nl, 0.0) + 0.75 * max(-nl, 0.0);
    vec3 color = v_color.rgb * (abs(v_across.y) < 0.06 ? 0.75 : 1.0);
    light = color * (frame.light_color.rgb * lit * sun_reaches(v_at) / 3.14159265 + sky_irradiance(face) * UNDER_TREES + lamps(toward, 0.6));
  } else if (kind >= 3) {
    // Snow: a loose clump of crystals tumbling as it falls, no two alike,
    // a disc where the lens has it out of focus, and a stroke where it went
    // by fast.
    float turned = v_facing.y;
    float glint = 1.0;
    if (v_facing.z < 0.0) {
      hides *= smoothstep(1.0, 0.25, abs(v_across.x)) * smoothstep(1.0, 0.55, abs(v_across.y));
    } else {
      float round_it = atan(v_across.y, v_across.x) + turned;
      float own = v_facing.z * 40.0;
      float ragged = 0.66 + 0.15 * sin(round_it * 2.0 + own) + 0.11 * sin(round_it * 5.0 + own * 2.3) + 0.07 * sin(round_it * 9.0 + own * 3.7);
      float clump = smoothstep(ragged, ragged - 0.35, r) * (0.72 + 0.28 * sin(v_across.x * 7.0 + own) * sin(v_across.y * 8.0 + turned));
      float disc = smoothstep(1.0, 0.86, r) * (0.7 + 0.3 * smoothstep(0.5, 0.92, r));
      hides *= mix(clump, disc, smoothstep(0.35, 0.75, v_facing.x));
      // Its flat faces catch the light in turn.
      glint = 0.8 + 0.5 * pow(0.5 + 0.5 * sin(turned * 2.0 + own), 6.0);
    }
    vec3 around = 0.5 * (sky_irradiance(vec3(0.0, 1.0, 0.0)) + sky_irradiance(-toward));
    light = v_color.rgb * (around + frame.light_color.rgb * sun_reaches(v_at) * (0.16 + 0.9 * pow(into, 8.0)) * glint + lamps(toward, 1.4));
  } else {
    // Rain: what's seen through a drop is nearly all sky, brightest
    // against the light.
    if (kind == 2 && v_facing.x > 0.5) {
      // The crown a drop throws up: a thin ragged ring, opening as it
      // rises, seen mostly at its sides.
      float high = v_across.y * 0.5 + 0.5;
      float side = abs(v_across.x) / mix(0.55, 0.95, high * high);
      float top = 0.72 + 0.2 * sin(v_across.x * 9.0 + v_facing.y * 40.0);
      hides *= smoothstep(1.0, 0.85, side) * mix(0.2, 1.0, side * side * side) * smoothstep(top, top - 0.4, high);
    } else {
      hides *= smoothstep(1.0, 0.2, abs(v_across.x)) * smoothstep(1.0, 0.0, abs(v_across.y));
    }
    vec3 around = 0.62 * sky_irradiance(vec3(0.0, 1.0, 0.0)) + 0.25 * sky_irradiance(-toward);
    light = around * 1.25 + frame.light_color.rgb * sun_reaches(v_at) * (0.03 + 1.6 * pow(into, 24.0)) + lamps(toward, kind == 2 ? 1.0 : 5.0);
  }
  if (hides < 0.002) {
    discard;
  }
  frag = vec4(light * hides, 1.0 - hides);
}
