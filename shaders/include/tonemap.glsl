// Linear light to what the window shows: ACES filmic tone mapping, then
// sRGB encoding. Light far past what the screen holds goes toward white,
// as it does on film: each channel clipped by itself, a low sun's, with
// next to no blue in it, would turn a flat bright yellow.
vec3 to_display(vec3 x) {
  float peak = max(x.r, max(x.g, x.b));
  x = mix(x, vec3(peak), 0.7 * smoothstep(1.5, 14.0, peak));
  vec3 c = clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
  return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}
