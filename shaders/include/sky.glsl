// The sky seen along direction `d`: a gradient from the zenith down to the
// horizon, the ground below it, and the sun's disk and glow.
vec3 sky_color(vec3 d) {
  vec3 c;
  if (d.y >= 0.0) {
    c = mix(frame.horizon.rgb, frame.zenith.rgb, pow(d.y, 0.45));
  } else {
    c = mix(frame.horizon.rgb, frame.ground.rgb, pow(-d.y, 0.35));
  }
  vec3 to_sun = normalize(-frame.light_dir.xyz);
  float s = max(dot(d, to_sun), 0.0);
  c += frame.light_color.rgb * (pow(s, 900.0) * 25.0 + pow(s, 12.0) * 0.12);
  return c;
}

// The light arriving at a surface facing `n` from the whole sky and
// ground around it, without the sun's own disk.
vec3 sky_irradiance(vec3 n) {
  vec3 above = mix(frame.horizon.rgb, frame.zenith.rgb, 0.55);
  return mix(frame.ground.rgb, above, n.y * 0.5 + 0.5);
}
