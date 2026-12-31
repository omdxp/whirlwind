// The time of year on what it changes: snow lying on what the open sky
// is over, down to a level that comes and goes; broad leaves turning and
// coming down, and lying about; blossom and new grass. Which of it there is
// is in `frame.season` and `frame.falls`.
//
// Include after weather.glsl.
#ifndef SEASON_GLSL
#define SEASON_GLSL

// What a leaf's look says it is in x: needles and other evergreens, a
// broad leaf that turns and falls, or a blade of grass.
const float LEAF_BROAD = 1.0;
const float LEAF_BLADE = 2.0;
// Fresh snow, and what broad leaves turn to, first to last.
const vec3 SNOW = vec3(0.78, 0.83, 0.89);
const vec3 LEAF_GOLD = vec3(0.45, 0.255, 0.028);
const vec3 LEAF_ORANGE = vec3(0.41, 0.135, 0.018);
const vec3 LEAF_RED = vec3(0.25, 0.045, 0.02);
const vec3 LEAF_BROWN = vec3(0.13, 0.066, 0.03);
const vec3 BLOSSOM = vec3(0.72, 0.5, 0.55);
const float LEAF_KINDS = 16.0;
// What a broad leaf's green averages, which the picture on it is held to.
const float LEAF_GREEN = 0.075;

// Which of `LEAF_KINDS` a leaf is, 0 to 1, by the whole part of its
// texture's u, which repeats: every leaf of a tree falls in its own time.
float leaf_own(vec2 uv) {
  return (mod(floor(uv.x + 1e-3), LEAF_KINDS) + 0.5) / LEAF_KINDS;
}

// Whether a leaf looking `look` is still on its tree.
bool leaf_fallen(vec4 look, vec2 uv) {
  return abs(look.x - LEAF_BROAD) < 0.5 && leaf_own(uv) < frame.season.z;
}

// Whether the twig a fallen leaf hung on is at `uv` of the leaf's picture, a
// ninth of its texture, 0 or 1, no thinner than `least` of its width: a
// stem from its foot with two smaller ones either side.
float twig_there(vec2 uv, float least) {
  vec2 at = vec2(abs(fract(uv.x * 3.0) - 0.5), 1.0 - fract(uv.y * 3.0));
  // A bare tree has far fewer twigs than it had leaves.
  if (fract(leaf_own(uv) * 37.0 + 0.31 * floor(fract(uv.x) * 3.0) + 0.57 * floor(fract(uv.y) * 3.0)) > 0.42) {
    return 0.0;
  }
  float thin = max(least, 0.0) * 0.6;
  if (at.x < max(0.036 * (1.15 - at.y), thin)) {
    return 1.0;
  }
  // Its side twigs only where they're wide enough to see.
  for (int k = 0; k < 2 && least < 0.07; k++) {
    float from = 0.24 + 0.3 * float(k);
    float out_by = (at.y - from) * (0.75 - 0.2 * float(k));
    if (out_by > 0.0 && out_by < 0.36 && abs(at.x - out_by) < max(0.018 * (1.1 - out_by * 2.0), thin * 0.8)) {
      return 1.0;
    }
  }
  return 0.0;
}

// How solid a masked surface is at `uv`, `alpha` on its picture: a leaf's is
// its twig's once it's down. Sample before branching on anything, as
// which of a picture's sizes is read comes from the pixels beside it.
float solid_there(float alpha, bool leaf, vec4 look, vec2 uv, vec2 uv_wide) {
  return leaf && leaf_fallen(look, uv) ? twig_there(uv, 1.5 * length(uv_wide)) : alpha;
}

// How much snow lies out in the open at `world`, 0 to 1: none well under
// the level it lies down to, which wanders.
float snow_lies(vec3 world) {
  float over = world.y - frame.season.x;
  if (over < -260.0) {
    return 0.0;
  }
  over += 130.0 * (weather_noise(world.xz * 0.0041 + 7.0) - 0.5) + 60.0 * (weather_noise(world.xz * 0.021 + 3.0) - 0.5);
  return smoothstep(-110.0, 150.0, over);
}

// Green `c` at `world`, grass or a wood seen from afar, as the season has
// it.
vec3 green_season(vec3 c, vec3 world) {
  float turned = frame.season.y;
  float bloom = frame.season.w;
  // Where snow lies the grass it slid off is dead till spring.
  float dead = snow_lies(world);
  if (turned <= 0.0 && bloom <= 0.0 && dead <= 0.0) {
    return c;
  }
  float green = smoothstep(0.04, 0.4, (c.g - max(c.r, c.b)) / max(c.g, 1e-3));
  float light = dot(c, vec3(0.2126, 0.7152, 0.0722));
  float patches = 0.6 * weather_noise(world.xz * 0.027 + 5.0) + 0.4 * weather_noise(world.xz * 0.19);
  vec3 straw = light * vec3(1.62, 1.08, 0.42);
  c = mix(c, straw, green * turned * (0.35 + 0.55 * patches));
  c = mix(c, light * vec3(1.3, 1.05, 0.72), green * dead * (0.75 + 0.2 * patches));
  vec3 fresh = c * vec3(0.86, 1.16, 0.62);
  return mix(c, fresh, green * bloom * (0.5 + 0.5 * patches));
}

// Leaf colour `c` at `world`, of a leaf looking `look`.
vec3 leaf_season(vec3 c, vec4 look, vec2 uv, vec3 world) {
  if (abs(look.x - LEAF_BLADE) < 0.5) {
    return green_season(c, world);
  }
  if (abs(look.x - LEAF_BROAD) > 0.5) {
    return c;
  }
  float own = leaf_own(uv);
  // Its twig, where it's down.
  if (own < frame.season.z) {
    return vec3(0.085, 0.068, 0.055);
  }
  // One tree turns before the next, and to its own colours.
  float tree = weather_noise(world.xz * 0.085 + 40.0);
  float turned = clamp(frame.season.y * 1.9 - 0.9 * (0.62 * tree + 0.38 * own), 0.0, 1.0);
  float texture_light = clamp(dot(c, vec3(0.2126, 0.7152, 0.0722)) / LEAF_GREEN, 0.45, 1.9);
  if (turned > 0.0) {
    float hue = fract(tree * 2.9 + 0.35 * own);
    vec3 to = mix(LEAF_GOLD, LEAF_ORANGE, smoothstep(0.35, 0.7, hue));
    to = mix(to, LEAF_RED, smoothstep(0.72, 0.95, hue));
    to = mix(to, LEAF_BROWN, 0.75 * smoothstep(0.55, 1.0, own * frame.season.z * 1.6));
    c = mix(c, to * texture_light, smoothstep(0.0, 1.0, turned));
  }
  float bloom = frame.season.w;
  if (bloom > 0.0) {
    bool blossoms = weather_noise(world.xz * 0.061 + 90.0) > 0.5 && own > 0.18;
    vec3 fresh = blossoms ? BLOSSOM * mix(1.0, texture_light, 0.4) : vec3(0.13, 0.19, 0.04) * texture_light;
    c = mix(c, fresh, bloom);
  }
  return c;
}

// Fallen leaves lying flat at `p`, seen from `away` metres: their colour,
// and in alpha how much of the ground they hide. Two sizes of cell, a leaf
// here and there in each, more where they've blown together.
vec4 litter(vec2 p, float away, float gathered) {
  float lying = frame.falls.w;
  if (lying <= 0.0) {
    return vec4(0.0);
  }
  float drift = 0.55 * weather_noise(p * 0.23 + 13.0) + 0.45 * weather_noise(p * 0.9 + 31.0);
  float share = clamp(lying * (smoothstep(0.32, 0.78, drift) + gathered), 0.0, 1.0) * 0.8;
  // Past where one can be made out, only the colour they add up to.
  float apart = 1.0 - smoothstep(9.0, 26.0, away);
  vec4 sum = vec4(mix(LEAF_ORANGE, LEAF_BROWN, 0.45), share * 0.42);
  if (apart <= 0.0) {
    return sum;
  }
  vec4 seen = vec4(0.0);
  for (int k = 0; k < 3; k++) {
    float cell = 0.085 + 0.022 * float(k);
    vec2 q = p / cell + float(k) * vec2(17.3, 5.7);
    vec2 c = floor(q);
    if (weather_hash(c + 0.5) > share) {
      continue;
    }
    float turn = 6.2831853 * weather_hash(c + 3.1);
    vec2 d = q - c - 0.5 - 0.16 * (vec2(weather_hash(c + 7.7), weather_hash(c + 9.2)) - 0.5);
    d = mat2(cos(turn), sin(turn), -sin(turn), cos(turn)) * d;
    // Pointed at both ends, wavy at its edge, a rib down the middle.
    float along = clamp(d.x / 0.46, -1.0, 1.0);
    float wide = 0.24 * (1.0 - along * along) * (0.9 + 0.16 * sin(d.x * 42.0));
    float edge = max(0.03, away * 0.004);
    float in_it = smoothstep(edge, -edge, abs(d.y) - wide) * step(abs(d.x), 0.46);
    float hue = weather_hash(c + 21.0);
    vec3 color = mix(mix(LEAF_GOLD, LEAF_ORANGE, smoothstep(0.1, 0.5, hue)), LEAF_BROWN, smoothstep(0.45, 0.8, hue));
    color *= 0.75 + 0.5 * weather_hash(c + 33.0) - 0.3 * smoothstep(0.03, 0.0, abs(d.y));
    seen = mix(seen, vec4(color, 1.0), in_it);
  }
  return mix(sum, seen, apart);
}

// Small flowers open in new grass at `p`, laid over `c`.
vec3 flowers(vec3 c, vec2 p, float away) {
  float bloom = frame.season.w;
  float near = 1.0 - smoothstep(14.0, 60.0, away);
  if (bloom <= 0.0 || near <= 0.0) {
    return c;
  }
  float patch_of = smoothstep(0.45, 0.75, weather_noise(p * 0.16 + 60.0));
  for (int k = 0; k < 2; k++) {
    vec2 q = p / (0.11 + 0.05 * float(k)) + float(k) * 31.7;
    vec2 cell = floor(q);
    if (weather_hash(cell + 2.3) > 0.22 * patch_of * bloom) {
      continue;
    }
    vec2 d = q - cell - 0.5 + 0.3 * (vec2(weather_hash(cell), weather_hash(cell + 8.0)) - 0.5);
    float r = length(d);
    float kind = weather_hash(vec2(k, 3) + floor(p * 0.21));
    vec3 petals = kind < 0.45 ? vec3(0.8, 0.78, 0.7) : (kind < 0.8 ? vec3(0.78, 0.52, 0.03) : vec3(0.36, 0.2, 0.6));
    vec3 flower = r < 0.05 ? vec3(0.7, 0.42, 0.03) : petals;
    c = mix(c, flower, smoothstep(0.17, 0.13, r + 0.03 * sin(8.0 * atan(d.y, d.x))) * near);
  }
  return c;
}

// Snow on a surface at `world` facing `geometric`, `open` as much of the
// sky as it's under, 0 to 1; `clings` how well it holds to it, 0 to 1:
// little where it's trodden, driven over or warm. Returns how much of the
// surface it hides.
float snow_surface(vec3 world, vec3 geometric, float up, float open, float clings, inout vec3 n, inout vec3 base, inout float rough, inout float metallic) {
  float lies = snow_lies(world);
  if (lies <= 0.0 || clings <= 0.0) {
    return 0.0;
  }
  vec2 p = world.xz;
  float away = length(world - frame.eye.xyz);
  // Each finer than the last and turned from it, so none line up.
  vec2 q = TURN * p;
  vec2 r = TURN * q;
  float grain = 0.26 * weather_noise(q * 0.09 + 3.0) + 0.24 * weather_noise(r * 0.37 + 5.0) + 0.22 * weather_noise(q * 1.3 + 9.0) +
    0.16 * weather_noise(r * 4.1) + 0.12 * weather_noise(q * 11.3);
  // Steeper things hold it the more there is.
  float holds = mix(0.95, 0.46, lies);
  float cover = smoothstep(holds - 0.11, holds + 0.11, up + (grain - 0.5) * 0.4);
  // Thin, it lies in patches.
  float deep = lies * clings * open;
  cover *= smoothstep(0.0, 0.2, deep - 0.62 * grain * (1.0 - 0.75 * deep));
  if (cover <= 0.0) {
    return 0.0;
  }
  // Its own soft relief over what's under it: drifts, and crust near by.
  vec2 e = vec2(0.35, 0.0);
  float at = weather_noise(p * 0.8);
  vec2 slope = 0.22 * vec2(weather_noise((p + e.xy) * 0.8) - at, weather_noise((p + e.yx) * 0.8) - at) / e.x;
  float near = 1.0 - smoothstep(5.0, 22.0, away);
  if (near > 0.0) {
    vec2 f = vec2(0.02, 0.0);
    float fine = weather_noise(p * 21.0);
    slope += near * 0.0035 * vec2(weather_noise((p + f.xy) * 21.0) - fine, weather_noise((p + f.yx) * 21.0) - fine) / f.x;
  }
  vec3 soft = normalize(geometric - vec3(slope.x, 0.0, slope.y) + vec3(0.0, 0.35, 0.0));
  n = normalize(mix(n, soft, cover * 0.92));
  vec3 snow = SNOW * (0.93 + 0.1 * grain);
  // Where it's thin or trodden it's grey and wet.
  snow *= mix(vec3(0.5, 0.51, 0.54), vec3(1.0), smoothstep(0.12, 0.55, deep));
  base = mix(base, snow, cover);
  rough = mix(rough, 0.72, cover);
  metallic *= 1.0 - cover;
  return cover;
}

// Colour `c` of what a ray met at `p` facing `nrm`, without what only
// shows from close by: `kind` its `LOOK_`, `look` its parameters.
vec3 season_met(vec3 c, vec3 p, vec3 nrm, float kind, vec4 look, vec2 uv) {
  if (abs(kind - 10.0) < 0.5) {
    c = leaf_season(c, look, uv, p);
    nrm.y = abs(nrm.y);
  } else if (abs(kind - 8.0) < 0.5 || abs(kind - 9.0) < 0.5) {
    c = green_season(c, p);
  }
  float lies = snow_lies(p);
  return mix(c, SNOW, lies * smoothstep(0.45, 0.8, nrm.y));
}

#endif
