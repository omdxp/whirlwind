// Ground: two surfaces, each laid flat over the world by where it lies and
// not by texture coordinates, which say instead how the two mix: u how much
// of the second there is, 0 to 1, and v how dry it lies, 1 parched, 0 lush
// and down to -1 soaked. Which of the two shows at a point goes by their
// heights, in their colours' alpha, so grass comes up between stones and
// gravel lies in the low places of the earth beside it.
//
// Include in `surface.glsl` where LAYERED is defined: the first surface's
// layer is in the look's x, the second's in z with its roughness in w, and
// the second's tint is in the emission, as ground doesn't glow.

// Metres each surface repeats over, as `GROUND_TILE` in reflections.glsl
// has it.
const float GROUND_METRES = 3.0;
// What ground is tinted where it's lush and where it's parched.
const vec3 GROUND_LUSH = vec3(0.62, 0.84, 0.95);
const vec3 GROUND_PARCHED = vec3(1.36, 1.12, 1.05);

// How far a picture laid over ground may reach, as in render3d_vk.fn, and
// how many times lighter than white it may leave it.
const float LAID_REACH = 4096.0;
const float LAID_LIGHTER = 4.0;

// What ground `s` is tinted where a picture's laid over it, how far in
// alpha: a square round the world's middle, north up, its layer and how
// far it reaches told below 0 where metalness would be.
vec4 ground_laid(Surface s) {
  float told = -s.params.x;
  if (told < 1.0) {
    return vec4(0.0);
  }
  float layer = floor(told / LAID_REACH);
  float reach = told - layer * LAID_REACH;
  vec2 at = s.world.xz / (2.0 * reach) + 0.5;
  if (any(lessThan(at, vec2(0.0))) || any(greaterThan(at, vec2(1.0)))) {
    return vec4(0.0);
  }
  vec4 laid = textureGrad(base_tex, vec3(at, layer), s.world_dx.xz / (2.0 * reach), s.world_dy.xz / (2.0 * reach));
  return vec4(laid.rgb * LAID_LIGHTER, laid.a);
}

// One surface at a point: its colour with its height in alpha, and its
// normal in the plane it's laid on.
struct Laid {
  vec4 color;
  vec3 bend;
};

// Where in its surface patch `one` is taken from.
vec2 patch_from(float one) {
  return vec2(weather_hash(vec2(one, 3.0)), weather_hash(vec2(one, 8.0)));
}

// Surface `layer` at `at`, repeats over it, changing by `dx` and `dy` a
// pixel; `far`, from 0 to 1, how much of it is taken a second time larger
// and turned, so from a distance no repeat shows. Near by it's made of
// patches a few steps across, each from elsewhere in the surface, the
// higher of two showing where they meet, so no stone is seen twice;
// `patches` how many there are to a step of the noise they follow, fewer
// for stones big enough to see one cut.
Laid ground_layer(float layer, vec2 at, vec2 dx, vec2 dy, float far, float patches) {
  Laid l;
  // Turned and wandering, so no edge of one runs straight.
  const mat2 ASKEW = mat2(0.809, 0.588, -0.588, 0.809);
  vec2 over = ASKEW * at + 0.45 * vec2(weather_noise(at * 2.1 + 5.0), weather_noise(at * 2.1 + 41.0));
  float which = weather_noise(over * 0.118 * patches + 19.1) * patches;
  float one = floor(which);
  vec2 here = at + patch_from(one);
  vec2 there = at + patch_from(one + 1.0);
  vec4 a = textureGrad(base_tex, vec3(here, layer), dx, dy);
  vec4 b = textureGrad(base_tex, vec3(there, layer), dx, dy);
  float w = smoothstep(-0.12, 0.12, (which - one - 0.5) * 1.6 + (b.a - a.a) * 0.7);
  l.color = mix(a, b, w);
  if (far > 0.0) {
    const mat2 turned = mat2(0.1764, 0.1141, -0.1141, 0.1764);
    vec3 broad = textureGrad(base_tex, vec3(turned * at + 0.37, layer), turned * dx, turned * dy).rgb;
    l.color.rgb = mix(l.color.rgb, broad, 0.5 * far);
  }
  l.bend = mix(textureGrad(normal_tex, vec3(here, layer), dx, dy).xyz, textureGrad(normal_tex, vec3(there, layer), dx, dy).xyz, w) * 2.0 - 1.0;
  return l;
}

// Both of ground `s`'s surfaces mixed, laid on the plane `at` runs over.
Laid ground_mix(Surface s, vec2 at, vec2 dx, vec2 dy, float far, float waver, out float second) {
  Laid a = ground_layer(max(s.look.x, 0.0), at, dx, dy, far, 7.0);
  Laid b = ground_layer(max(s.look.z, 0.0), at + 0.5, dx, dy, far, 7.0);
  float ahead = (clamp(s.uv.x, 0.0, 1.0) * 2.0 - 1.0) * 1.35 + (b.color.a - a.color.a) + waver;
  second = smoothstep(-0.09, 0.09, ahead);
  Laid l;
  l.color = vec4(mix(a.color.rgb * s.base.rgb, b.color.rgb * s.emissive.rgb, second), 1.0);
  l.bend = mix(a.bend, b.bend, second);
  return l;
}

// The way east along a surface facing `geometric`, or up it where it faces
// east itself.
vec3 eastward(vec3 geometric) {
  vec3 along = abs(geometric.x) > 0.95 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
  return normalize(along - geometric * dot(along, geometric));
}

// The colour, normal and roughness of ground `s`, facing `geometric`.
void ground_surface(Surface s, vec3 geometric, out vec3 color, out vec3 n, out float rough) {
  float away = length(s.world - frame.eye.xyz);
  float far = smoothstep(6.0, 60.0, away);
  float waver = (weather_noise(s.world.xz * 1.9) - 0.5) * 0.3;
  float second;
  Laid flat_on = ground_mix(s, s.world.xz / GROUND_METRES, s.world_dx.xz / GROUND_METRES, s.world_dy.xz / GROUND_METRES, far, waver, second);
  vec3 east = eastward(geometric);
  vec3 north = cross(geometric, east);
  color = flat_on.color.rgb;
  flat_on.bend.xy *= s.params.z;
  n = mat3(east, north, geometric) * flat_on.bend;
  // On a steep face the surface laid from above would smear: it's laid
  // from the side it faces.
  float steep = smoothstep(0.78, 0.6, geometric.y);
  if (steep > 0.0) {
    bool by_x = abs(geometric.x) > abs(geometric.z);
    vec2 at = (by_x ? s.world.zy : s.world.xy) * vec2(1.0, -1.0) / GROUND_METRES;
    vec2 dx = (by_x ? s.world_dx.zy : s.world_dx.xy) * vec2(1.0, -1.0) / GROUND_METRES;
    vec2 dy = (by_x ? s.world_dy.zy : s.world_dy.xy) * vec2(1.0, -1.0) / GROUND_METRES;
    float ignored;
    Laid side_on = ground_mix(s, at, dx, dy, far, waver, ignored);
    vec3 across = by_x ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
    across = normalize(across - geometric * dot(across, geometric));
    vec3 up = vec3(0.0, 1.0, 0.0);
    up = normalize(up - geometric * dot(up, geometric));
    side_on.bend.xy *= s.params.z;
    color = mix(color, side_on.color.rgb, steep);
    n = mix(n, mat3(across, up, geometric) * side_on.bend, steep);
  }
  n = normalize(n);
  // Broad patches a little lighter and darker, as no ground is one colour.
  color *= 0.84 + 0.32 * (weather_noise(s.world.xz * 0.043) * 0.6 + weather_noise(s.world.xz * 0.31) * 0.4);
  float dry = clamp(s.uv.y, 0.0, 1.0);
  float soaked = clamp(-s.uv.y, 0.0, 1.0);
  // What stands in the river is wet as far as it laps.
  soaked = max(soaked, 1.0 - smoothstep(0.04, 0.22 + 0.2 * waver, s.world.y - frame.weather.w));
  vec4 laid = ground_laid(s);
  color *= mix(mix(GROUND_LUSH, GROUND_PARCHED, dry), laid.rgb, laid.a);
  rough = mix(s.params.y, s.look.w, second);
  color *= mix(1.0, 0.52, soaked);
  rough = clamp(mix(rough, min(rough, 0.32), soaked), 0.04, 1.0);
}

// Surface `layer` laid over a mountain from the three ways it can face,
// repeating every `metres`: how light it is against its own mean, and in
// xyz how it bends the normal `geometric`.
vec4 crag_relief(float layer, Surface s, vec3 geometric, float metres) {
  vec3 w = pow(abs(geometric), vec3(5.0));
  w /= w.x + w.y + w.z;
  vec3 sum = vec3(0.0);
  float light = 0.0;
  const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);
  float mean = dot(textureLod(base_tex, vec3(0.5, 0.5, layer), 20.0).rgb, LUMA);
  for (int k = 0; k < 3; k++) {
    if (w[k] < 0.04) {
      continue;
    }
    vec2 at = (k == 0 ? s.world.zy : (k == 1 ? s.world.xz : s.world.xy)) / metres;
    vec2 dx = (k == 0 ? s.world_dx.zy : (k == 1 ? s.world_dx.xz : s.world_dx.xy)) / metres;
    vec2 dy = (k == 0 ? s.world_dy.zy : (k == 1 ? s.world_dy.xz : s.world_dy.xy)) / metres;
    vec3 u = k == 0 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
    vec3 v = k == 1 ? vec3(0.0, 0.0, -1.0) : vec3(0.0, 1.0, 0.0);
    if (k != 1) {
      at.y = -at.y;
      dx.y = -dx.y;
      dy.y = -dy.y;
    }
    light += w[k] * dot(textureGrad(base_tex, vec3(at, layer), dx, dy).rgb, LUMA) / max(mean, 1e-3);
    vec2 bend = textureGrad(normal_tex, vec3(at, layer), dx, dy).xy * 2.0 - 1.0;
    sum += w[k] * (u * bend.x + v * bend.y);
  }
  return vec4(sum - geometric * dot(sum, geometric), light);
}

// Bare limestone's own colour.
const vec3 CRAG_STONE = vec3(0.24, 0.225, 0.2);
// How wide the rock on a cliff repeats, in metres, smallest first: its
// cracks, its ledges and its beds.
const float CRAG_METRES[3] = float[3](8.3, 37.0, 163.0);

// The rock of a cliff at a point, seen from the side it faces: each size of
// it over the next, so there's some to see from near and far, each made of
// patches from elsewhere in the surface so no ledge is seen twice. How
// light it is in w and how it bends the normal in xyz.
vec4 cliff_relief(float layer, Surface s, vec3 geometric) {
  const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);
  float mean = max(dot(textureLod(base_tex, vec3(0.5, 0.5, layer), 20.0).rgb, LUMA), 1e-3);
  float wide = max(length(s.world_dx), length(s.world_dy));
  vec2 side = pow(abs(geometric.xz), vec2(4.0)) + 1e-5;
  side /= side.x + side.y;
  vec3 bend = vec3(0.0);
  float light = 1.0;
  for (int o = 0; o < 3; o++) {
    float metres = CRAG_METRES[o];
    // Too small to make out from here.
    float seen = 1.0 - smoothstep(metres * 0.05, metres * 0.2, wide);
    if (seen <= 0.0) {
      continue;
    }
    float here = 0.0;
    for (int k = 0; k < 2; k++) {
      if (side[k] < 0.06) {
        continue;
      }
      vec2 at = (k == 0 ? s.world.zy : s.world.xy) * vec2(1.0, -1.0) / metres;
      vec2 dx = (k == 0 ? s.world_dx.zy : s.world_dx.xy) * vec2(1.0, -1.0) / metres;
      vec2 dy = (k == 0 ? s.world_dy.zy : s.world_dy.xy) * vec2(1.0, -1.0) / metres;
      float which = weather_noise(at * 0.9 + 7.0 * float(o) + 3.7 * float(k)) * 6.0;
      float one = floor(which);
      vec2 a = at + patch_from(one);
      vec2 b = at + patch_from(one + 1.0);
      float t = smoothstep(0.3, 0.7, which - one);
      here += side[k] * dot(mix(textureGrad(base_tex, vec3(a, layer), dx, dy).rgb, textureGrad(base_tex, vec3(b, layer), dx, dy).rgb, t), LUMA) / mean;
      vec2 tilt = mix(textureGrad(normal_tex, vec3(a, layer), dx, dy).xy, textureGrad(normal_tex, vec3(b, layer), dx, dy).xy, t) * 2.0 - 1.0;
      vec3 u = k == 0 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
      bend += seen * side[k] * (u * tilt.x + vec3(0.0, tilt.y, 0.0));
    }
    light *= mix(1.0, clamp(here / (side.x < 0.06 ? side.y : side.y < 0.06 ? side.x : 1.0), 0.35, 1.9), seen);
  }
  return vec4(bend - geometric * dot(bend, geometric), light);
}

// A mountain's surface: `color` and `n` as its own picture of the whole
// range has them, given the relief of rock seen near by, which the picture
// is too coarse for: a little of it under snow, woods and grass, and none
// from where the picture says it all. A picture taken from above smears down
// a cliff, so there it holds no more than broad colour, for rock laid from
// the side.
void crag_surface(Surface s, vec3 geometric, inout vec3 color, inout vec3 n) {
  float steep = smoothstep(0.8, 0.58, geometric.y + 0.16 * (weather_noise(s.world.xz * 0.06 + s.world.y * 0.03) - 0.5));
  if (steep > 0.0) {
    vec4 rock = cliff_relief(max(s.look.z, 0.0), s, geometric);
    // Barer the steeper it is, but for moss and what's rooted in it.
    float grey = dot(color, vec3(0.2126, 0.7152, 0.0722));
    float bare = smoothstep(0.7, 0.35, geometric.y);
    vec3 stone = mix(color, mix(vec3(grey), CRAG_STONE, 0.6), 0.75 * bare);
    color = mix(color, stone * rock.w, steep);
    n = normalize(mix(n, geometric + rock.xyz * 1.4, steep));
  }
  float near = 1.0 - smoothstep(90.0, 700.0, length(s.world - frame.eye.xyz));
  if (near <= 0.0) {
    return;
  }
  float layer = max(s.look.z, 0.0);
  float snow = smoothstep(0.42, 0.7, min(color.r, min(color.g, color.b)));
  float green = smoothstep(0.01, 0.06, color.g - max(color.r, color.b));
  near *= 1.0 - steep;
  float bare = (smoothstep(0.93, 0.72, geometric.y) * (1.0 - 0.75 * snow) * (1.0 - 0.6 * green) + 0.18) * near;
  vec4 wide = crag_relief(layer, s, geometric, 31.0);
  vec4 close = crag_relief(layer, s, geometric, 7.3);
  float light = clamp(wide.w, 0.4, 1.8) * mix(1.0, clamp(close.w, 0.4, 1.7), 0.7);
  color *= mix(1.0, light, clamp(bare, 0.0, 1.0));
  n = normalize(n + (wide.xyz + close.xyz) * bare);
}
