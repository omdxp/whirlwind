// Rain on what it falls on, for drawing a surface and for rays meeting it
// alike, after Lagarde's wet surfaces ("Water drop 2b", 2013): soaked,
// what isn't metal darkens as water fills its pores, and a film of water
// smooths every surface; on ground facing up, puddles gather where the
// ground dips, as noise has it, flat dark mirrors stirred by rings where
// drops land. How wet is in `frame.weather`.

#ifndef WEATHER_GLSL
#define WEATHER_GLSL

// A number from 0 to 1 for `p`, to its nearest twentieth, taken as whole
// numbers. By a sine blown up, a corner reached from the cells either side
// of it came out as two, a float's last place apart, and cut the noise
// along straight lines.
float weather_hash(vec2 p) {
  ivec2 at = ivec2(round(p * 20.0));
  uint h = uint(at.x) * 0x9E3779B1u ^ uint(at.y) * 0x85EBCA77u;
  h = (h ^ (h >> 15)) * 0x2C1B3C6Du;
  h = (h ^ (h >> 12)) * 0x297A2D39u;
  return float((h ^ (h >> 15)) >> 8) / 16777216.0;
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

// Turns one layer of noise from the next, and from streets laid square.
const mat2 TURN = mat2(0.8, 0.6, -0.6, 0.8);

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

// How high the ground lies at `p` against what's round it, 0 to 1, as rain
// finds it: broad shallow hollows, turned a little at each finer size and
// drawn out of true by one another, so no pool is square or like the next.
float ground_dips(vec2 p) {
  vec2 bent = p + 1.6 * vec2(weather_noise(p * 0.45 + 17.0), weather_noise(p * 0.45 + 43.0));
  vec2 q = TURN * bent * 0.21;
  float sum = 0.0;
  float share = 0.52;
  for (int k = 0; k < 5; k++) {
    sum += share * weather_noise(q);
    q = TURN * q * 2.13 + 11.7;
    share *= 0.49;
  }
  return sum;
}

// `n` and `geometric`, `base`, `rough` and `metallic` at `world`, wetted,
// as much of a film on it as `film`: unchanged when it's dry.
void wet_surface(vec3 world, vec3 geometric, inout vec3 n, inout vec3 base, inout float rough, float metallic, float film) {
  float wet = frame.weather.y;
  if (wet <= 0.0) {
    return;
  }
  // Paint, glass and anything else smooth sheds it: it's no darker for it,
  // and none stands there, or pools would slide over a car as it drove.
  float soaks = smoothstep(0.35, 0.6, rough);
  float porous = (1.0 - metallic) * soaks;
  base *= mix(1.0, 0.45, wet * porous);
  // It runs off a wall, whose stone keeps a duller skin of it than a road.
  float stays = mix(1.0, smoothstep(-0.2, 0.7, geometric.y) * 0.75 + 0.25, soaks);
  rough = mix(rough, min(rough, 0.15), wet * film * stays);
  // Puddles on what faces up, deepest where the noise dips, spreading as
  // it gets wetter.
  float up = smoothstep(0.94, 0.985, geometric.y) * soaks;
  float dip = ground_dips(world.xz);
  // A wide damp margin, where water's thin, then standing water with an
  // edge of its own.
  float level = wet * 0.47;
  float margin = up * (1.0 - smoothstep(level, level + 0.1, dip)) * film * film;
  float puddle = up * (1.0 - smoothstep(level - 0.035, level, dip));
  puddle *= film * film;
  // None in a river, whose water stands over them.
  puddle *= smoothstep(-0.05, 0.05, world.y - frame.weather.w);
  base *= 1.0 - 0.3 * margin * porous;
  rough = mix(rough, min(rough, 0.09), margin);
  n = normalize(mix(n, geometric, 0.6 * margin));
  if (puddle > 0.0) {
    base = mix(base, base * 0.35, puddle * porous);
    rough = mix(rough, 0.02, puddle);
    vec2 slope = frame.weather.x > 0.0 ? ripples(world.xz, frame.weather.z) * frame.weather.x : vec2(0.0);
    n = normalize(mix(n, normalize(vec3(-slope.x, 1.0, -slope.y)), puddle));
  }
}

#endif
