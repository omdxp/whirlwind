// Flowing water, as a river is, for drawing a surface and for rays meeting
// it alike: its normal from ripples, value noise at two sizes scrolling
// downstream at the flow's speed; foam along the banks, where the water
// meets them; and its colour and gloss. Across the river its texture
// coordinates run 0 to 1, along it in metres. How long it has flowed is in
// `frame.water.x`.
//
// Include after weather.glsl, whose noise it uses.

const vec3 RIVER_COLOR = vec3(0.018, 0.04, 0.035);
const float RIVER_ROUGH = 0.05;

// The ripples' height at `p`, metres across and along the water.
float ripple_height(vec2 p) {
  return weather_noise(p * 1.6) * 0.6 + weather_noise(p * 4.3) * 0.4;
}

// The water at texture coordinates `uv`, `width` metres wide, flowing at
// `speed` metres a second: its normal, colour and roughness.
void flowing_water(vec2 uv, float width, float speed, out vec3 n, out vec3 base, out float rough) {
  vec2 p = vec2(uv.x * width, uv.y - speed * frame.water.x);
  const float e = 0.05;
  float h = ripple_height(p);
  vec2 slope = vec2(ripple_height(p + vec2(e, 0.0)) - h, ripple_height(p + vec2(0.0, e)) - h) / e * 0.06;
  n = normalize(vec3(-slope.x, 1.0, -slope.y));
  // Foam where the water meets the banks, broken up by the ripples.
  float to_bank = min(uv.x, 1.0 - uv.x) * width;
  float foam = smoothstep(0.7, 0.05, to_bank) * smoothstep(0.35, 0.6, h);
  base = mix(RIVER_COLOR, vec3(0.75, 0.77, 0.76), foam);
  rough = mix(RIVER_ROUGH, 0.8, foam);
}
