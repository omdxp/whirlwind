// Height fog: thickest low down, thinning exponentially going up, its
// colour the sky behind it, so distant ground fades into the horizon.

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
  vec3 toward = normalize(vec3(d.x, max(d.y, 0.0), d.z) + vec3(0.0, 1e-4, 0.0));
  return mix(color, sky_color(toward), amount);
}
