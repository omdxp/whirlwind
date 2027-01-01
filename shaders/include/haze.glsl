// How haze scatters the light falling through it, the same whether it's
// drawn over each surface or through a volume.

// The share of light scattered at angle `cos_theta` from the way it was
// going, per steradian, `g` of it forward rather than back, -1 to 1.
float henyey_greenstein(float cos_theta, float g) {
  float d = 1.0 + g * g - 2.0 * g * cos_theta;
  return (1.0 - g * g) / (4.0 * 3.14159265 * d * sqrt(d));
}

// The sky haze shows along `d` where nothing else says what light falls on
// it, or the horizon below it: with no clouds, which aren't in front of
// what the haze is.
vec3 haze_behind(vec3 d) {
  vec3 toward = normalize(vec3(d.x, max(d.y, 0.0), d.z) + vec3(0.0, 1e-4, 0.0));
  return clear_sky_light(toward) + sun_disk(toward) * clouds_through(toward);
}
