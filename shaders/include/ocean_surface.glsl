// What the sea's surface is at a point, for drawing it and for rays
// meeting it alike: its normal from the slopes the waves have there,
// glossy water over the deep blue-green light the sea gives back from
// under its surface, and foam where crests break, white and rough, broken
// into bubbles and streaks by the clouds' fine Worley noise.
//
// Include with `cloud_detail`, that noise, already declared.

#include "whirl.glsl"

// The light deep water gives back, linear, and how rough its surface is
// between the waves the simulation has; as `ocean_vk.fn` has them.
const vec3 WATER_COLOR = vec3(0.012, 0.045, 0.06);
const float WATER_ROUGH = 0.07;
const vec3 FOAM_COLOR = vec3(0.8, 0.82, 0.83);

// The surface at `world`, where the waves' slopes and stretches are
// `slope`, their foam `spread`, and their slopes' squares and product
// averaged over what's seen, `moments`: its normal, colour and roughness,
// rougher where slopes spread within what's seen, as far waves are.
void ocean_surface(vec3 world, vec4 slope, float spread, vec4 moments, out vec3 n, out vec3 base, out float rough) {
  vec4 whirl = frame.whirl;
  float turned = frame.whirling.x;
  bool whirls = whirl.w > 0.0 && length(world.xz - whirl.xy) < whirl.z * 2.6;
  if (whirls) {
    vec2 up = whirl_slope(world.xz, whirl, turned);
    slope.xy += up * (1.0 + slope.zw);
    // The spread is about the mean, which has moved.
    vec2 was = vec2(slope.x / (1.0 + slope.z), slope.y / (1.0 + slope.w)) - up;
    moments.xy += (was + up) * (was + up) - was * was;
  }
  n = normalize(vec3(-slope.x / (1.0 + slope.z), 1.0, -slope.y / (1.0 + slope.w)));
  // Where the simulation foams, the noise decides which bits are white,
  // the edge sharp: thin foam is a lace of bubbles, thick foam solid.
  vec3 grain = textureLod(cloud_detail, vec3(world.xz * 0.45, 0.3), 0.0).rgb;
  float bubbles = grain.r * 0.6 + grain.g * 0.3 + grain.b * 0.1;
  float foam = smoothstep(0.55, 0.7, clamp(spread, 0.0, 1.0) * (0.55 + 0.9 * bubbles));
  if (whirls) {
    vec2 at = whirl_streaks(world.xz, whirl, turned);
    vec3 long_torn = textureLod(cloud_detail, vec3(at, 0.3), 0.0).rgb;
    vec3 fine_torn = textureLod(cloud_detail, vec3(at * vec2(3.0, 5.0), 0.7), 0.0).rgb;
    float torn = clamp((long_torn.r * 0.55 + fine_torn.r * 0.45 - 0.4) / 0.4, 0.0, 1.0);
    // Whole where it's thick, threads where it thins.
    foam = max(foam, 0.9 * smoothstep(0.0, 0.4, whirl_foam(world.xz, whirl, turned) * 1.5 + torn - 0.95));
  }
  base = mix(WATER_COLOR, FOAM_COLOR, foam);
  // How far slopes spread about their mean, taken into the roughness: a
  // GGX surface's slopes spread, over both ways together, by its alpha
  // (roughness squared) squared.
  vec2 mean = vec2(slope.x / (1.0 + slope.z), slope.y / (1.0 + slope.w));
  float spread_sq = max(moments.x - mean.x * mean.x, 0.0) + max(moments.y - mean.y * mean.y, 0.0);
  float a = WATER_ROUGH * WATER_ROUGH;
  float water = sqrt(sqrt(a * a + spread_sq));
  rough = mix(min(water, 0.6), 0.8, foam);
}
