// Height fog: thickest low down, thinning exponentially going up, lit as
// the fog's volume is but with no shadows in it: by the sky, the ground
// and the sun through it where the world is lit by light probes, and
// otherwise the colour of the sky behind it, so distant ground fades into
// the horizon.
#include "haze.glsl"

// How much of the sun's light goes on forward, as `FOG_FORWARD` in
// fog_vk.fn has it.
const float HAZE_FORWARD = 0.2;

// How much of what's seen at `world` from the eye the fog hides, 0 to 1:
// the fog's thickness integrated exactly along the ray.
float fog_amount(vec3 world) {
  float density = frame.fog.x;
  if (density <= 0.0) {
    return 0.0;
  }
  float falloff = max(frame.fog.y, 1e-6);
  vec3 ray = world - frame.eye.xyz;
  float dist = length(ray);
  float dy = ray.y / max(dist, 1e-6);
  float at_eye = density * exp(-frame.eye.y * falloff);
  // Level rays take the limit, where the thickness barely changes.
  float along = abs(dy) < 1e-4 ? dist : (1.0 - exp(-dist * dy * falloff)) / (dy * falloff);
  return 1.0 - exp(-at_eye * along);
}

// `color` seen through the fog between the eye and `world`.
vec3 fogged(vec3 color, vec3 world) {
  float amount = fog_amount(world);
  if (amount <= 0.0) {
    return color;
  }
  vec3 d = normalize(world - frame.eye.xyz);
  if (frame.gi_grid.w == 0) {
    return mix(color, haze_behind(d), amount);
  }
  vec3 around = 0.5 * (sky_irradiance(vec3(0.0, 1.0, 0.0)) + sky_irradiance(vec3(0.0, -1.0, 0.0)));
  float forward = henyey_greenstein(dot(d, normalize(-frame.light_dir.xyz)), HAZE_FORWARD);
  return mix(color, around + frame.light_color.rgb * forward * cloud_shadow(world), amount);
}
