// Rain on what it falls on, for drawing a surface and for rays meeting it
// alike, after Lagarde's wet surfaces ("Water drop 2b", 2013): soaked,
// what isn't metal darkens as water fills its pores, and a film of water
// smooths every surface; on ground facing up, puddles gather where the
// ground dips, as noise has it, flat dark mirrors stirred by rings where
// drops land. How wet is in `frame.weather`.

float weather_hash(vec2 p) {
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// Value noise, smooth between whole numbers.
float weather_noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = p - i;
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(weather_hash(i), weather_hash(i + vec2(1, 0)), u.x),
    mix(weather_hash(i + vec2(0, 1)), weather_hash(i + vec2(1, 1)), u.x),
    u.y
  );
}

// The slope rings where drops land make on a puddle at `p`, `t` seconds
// in: each cell of a 30 cm grid has a drop land somewhere in it once a
// second, its ring spreading and fading.
vec2 ripples(vec2 p, float t) {
  vec2 slope = vec2(0.0);
  vec2 cell = floor(p / 0.3);
  for (int y = -1; y <= 1; y++) {
    for (int x = -1; x <= 1; x++) {
      vec2 c = cell + vec2(x, y);
      float phase = fract(t + weather_hash(c * 1.7));
      vec2 at = (c + vec2(weather_hash(c), weather_hash(c + 5.3))) * 0.3;
      vec2 d = p - at;
      float r = length(d);
      float ring = phase * 0.3;
      float wave = sin((r - ring) * 60.0) * exp(-abs(r - ring) * 40.0) * (1.0 - phase);
      slope += r > 1e-4 ? d / r * wave * 0.15 : vec2(0.0);
    }
  }
  return slope;
}

// `n` and `geometric`, `base`, `rough` and `metallic` at `world`, wetted,
// as much of a film on it as `film`: unchanged when it's dry.
void wet_surface(vec3 world, vec3 geometric, inout vec3 n, inout vec3 base, inout float rough, float metallic, float film) {
  float wet = frame.weather.y;
  if (wet <= 0.0) {
    return;
  }
  float porous = 1.0 - metallic;
  base *= mix(1.0, 0.45, wet * porous);
  rough = mix(rough, min(rough, 0.15), wet * film);
  // Puddles on what faces up, deepest where the noise dips, spreading as
  // it gets wetter.
  float up = smoothstep(0.85, 0.97, geometric.y);
  float dip = weather_noise(world.xz * 0.35) * 0.65 + weather_noise(world.xz * 1.3) * 0.35;
  float puddle = up * smoothstep(1.0 - wet * 0.45, 1.05 - wet * 0.45, 1.0 - dip);
  puddle *= film * film;
  // None in a river, whose water stands over them.
  puddle *= smoothstep(-0.05, 0.05, world.y - frame.weather.w);
  if (puddle > 0.0) {
    base = mix(base, base * 0.35, puddle * porous);
    rough = mix(rough, 0.02, puddle);
    vec2 slope = frame.weather.x > 0.0 ? ripples(world.xz, frame.weather.z) * frame.weather.x : vec2(0.0);
    n = normalize(mix(n, normalize(vec3(-slope.x, 1.0, -slope.y)), puddle));
  }
}
