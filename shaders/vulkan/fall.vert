#version 460
#extension GL_GOOGLE_include_directive : require
#ifdef RAY_QUERY
#extension GL_EXT_ray_query : require
#endif
// variant: RAY_QUERY
// What comes down out of the sky: a drop of rain, the splash one makes, a
// flake of snow, a leaf or a petal, one of many filling a box ahead of the
// camera and wrapping round in it, so the camera never leaves them. Where
// each is comes from its number and the time alone, and what it's drawn as
// from how it moved while the shutter was open, against the camera: at rest
// rain falls in short strokes, and rushing through it they lean and
// lengthen toward where the camera's going. Where rays are traced nothing
// falls under a roof, and splashes stand where drops land.
//
// `gl_InstanceIndex` holds which kind in its top bits, as `FALLS_` has it.
layout(location = 0) out vec2 v_across;
// Its colour before light, and how much of what's behind it hides.
layout(location = 1) flat out vec4 v_color;
layout(location = 2) flat out vec3 v_at;
layout(location = 3) flat out vec4 v_facing;

#include "frame.glsl"
#include "weather.glsl"
#include "season.glsl"
#ifdef RAY_QUERY
layout(set = 0, binding = 8) uniform accelerationStructureEXT scene;
#endif

const int FALLS_RAIN = 0;
const int FALLS_RAIN_FAR = 1;
const int FALLS_SPLASH = 2;
const int FALLS_SNOW = 3;
const int FALLS_SNOW_FAR = 4;
const int FALLS_LEAF = 5;
const int FALLS_PETAL = 6;

// Half the size of the box each fills, metres.
const vec3 BOX[7] = vec3[7](
  vec3(8.0, 7.0, 8.0), vec3(34.0, 22.0, 34.0), vec3(13.0, 0.0, 13.0), vec3(7.0, 6.0, 7.0),
  vec3(30.0, 20.0, 30.0), vec3(19.0, 11.0, 19.0), vec3(13.0, 9.0, 13.0)
);
// Droplets a splash throws up, and how long it lasts, seconds.
const int SPLASH_DROPS = 5;
const float SPLASH_LASTS = 0.26;
// How far over its ground a leaf falls from, metres.
const float LEAVES_UNDER = 13.0;
// A petal's colour on its own, thinner and dimmer than massed in blossom.
const vec3 PETAL_DEEP = vec3(0.36, 0.17, 0.21);
const vec3 PETAL_PALE = vec3(0.48, 0.32, 0.35);
// Half the lens's opening, and how far off it's focused, metres.
const float LENS_WIDE = 0.0045;
const float LENS_FOCUS = 9.0;

vec3 hash3(uint n) {
  uvec3 v = uvec3(n, n * 747796405u + 2891336453u, n * 1664525u + 1013904223u);
  v = v * 1664525u + 1013904223u;
  v.x += v.y * v.z;
  v.y += v.z * v.x;
  v.z += v.x * v.y;
  v ^= v >> 16u;
  v.x += v.y * v.z;
  v.y += v.z * v.x;
  v.z += v.x * v.y;
  return vec3(v) * (1.0 / 4294967295.0);
}

// How far the wind has gone by time `t`, blowing now one way and now
// another about its own.
vec3 wind_gone(float t) {
  vec2 wind = frame.wind.xy * 10.0;
  vec2 way = frame.blown.xy + wind * (t - frame.weather.z - 0.35 / 0.9 * cos(t * 0.9) - 0.2 / 2.3 * cos(t * 2.3 + 1.0));
  return vec3(way.x, 0.0, way.y);
}

// How far the eddies in the air have carried what's at `p` out of its way
// at `t`: broad slow ones as wide as a street, and smaller and quicker ones
// in them. What's near together goes together, what's apart its own way,
// round, back or up.
vec3 eddies(vec3 p, float t) {
  vec3 sum = 2.6 * vec3(
    sin(p.z * 0.23 + p.y * 0.17 + t * 0.47) + 0.7 * sin(p.x * 0.11 - t * 0.31),
    0.42 * sin(p.x * 0.27 + p.z * 0.21 + t * 0.41),
    cos(p.x * 0.21 - p.y * 0.19 + t * 0.39) + 0.7 * sin(p.z * 0.13 + t * 0.27)
  );
  sum += 0.62 * vec3(
    sin(p.y * 0.83 + p.z * 0.71 - t * 1.13),
    0.7 * sin(p.x * 0.79 - p.z * 0.61 + t * 1.27),
    sin(p.x * 0.67 + p.y * 0.73 + t * 1.07)
  );
  return sum + 0.17 * vec3(
    sin(p.z * 2.3 + p.y * 1.9 + t * 2.9),
    0.8 * sin(p.x * 2.1 + p.z * 2.6 - t * 3.1),
    sin(p.y * 2.4 - p.x * 2.2 + t * 2.7)
  );
}

// How far drop `r`, of the way `kind` falls and `d` millimetres across, has
// come by time `t` in still air and a steady wind, and in `drift` how far
// the eddies move it, against how far they move the air: a big drop goes
// through them, a flake goes with them.
vec3 fallen(int kind, vec3 r, float d, float t, out float drift) {
  if (kind <= FALLS_RAIN_FAR) {
    // Drops of one size fall at one speed: Atlas and others, 1973.
    float fast = max(9.65 - 10.3 * exp(-0.6 * d), 2.0);
    drift = mix(0.34, 0.1, smoothstep(1.0, 3.0, d));
    return wind_gone(t) * mix(0.5, 0.36, smoothstep(1.0, 3.0, d)) - vec3(0.0, fast * t, 0.0);
  }
  if (kind <= FALLS_SNOW_FAR) {
    // A big flake is a loose clump: it falls little faster than a small one.
    float fast = 0.45 + 0.028 * d + 0.25 * r.y;
    drift = 0.55 - 0.01 * d;
    // Rocking as it comes.
    float rocks = 0.035 * sin(t * (2.4 + 2.0 * r.x) + 6.28 * r.z);
    return wind_gone(t) * 0.18 + vec3(rocks, -fast * t, rocks * (r.x - 0.5));
  }
  // A leaf swings from side to side as it comes down, dropping fastest
  // through the middle of each swing.
  vec3 turn = r * 6.2831853;
  float petal = kind == FALLS_PETAL ? 0.6 : 1.0;
  float swings = 2.1 + 1.2 * r.x;
  vec2 aside = vec2(cos(turn.y), sin(turn.y)) * (0.32 + 0.25 * r.z) * petal;
  float s = sin(t * swings + turn.x);
  drift = 0.85;
  return wind_gone(t) * 0.42 + vec3(aside.x * s, 0.11 * petal * cos(2.0 * (t * swings + turn.x)) - (0.75 + 0.55 * r.y) * petal * t, aside.y * s);
}

// How far the camera, at `eye` and going `speed` metres a second, has moved
// what's at `p` with the air it pushes: drawn along after it, parted round
// it and set turning, less the further off.
vec3 stirred(vec3 p, vec3 eye, vec3 speed) {
  float fast = length(speed);
  if (fast < 0.05) {
    return vec3(0.0);
  }
  vec3 way = speed / fast;
  vec3 from = p - eye;
  vec3 aside = from - way * dot(from, way);
  vec3 out_of = aside / max(length(aside), 0.15);
  float near = exp(-dot(from, from) / 3.2);
  float pulled = 1.0 - exp(-fast * 0.12);
  return near * pulled * (way * 0.85 + out_of * 0.3 + cross(way, out_of) * 0.35);
}

void gone() {
  gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}

#ifdef RAY_QUERY
// How far along `way` from `p` anything is, up to `most`.
float reach_of(vec3 p, vec3 way, float most) {
  rayQueryEXT q;
  rayQueryInitializeEXT(q, scene, gl_RayFlagsOpaqueEXT, 0xFF, p, 0.0, way, most);
  while (rayQueryProceedEXT(q)) {
  }
  return rayQueryGetIntersectionTypeEXT(q, true) == gl_RayQueryCommittedIntersectionNoneEXT ? most : rayQueryGetIntersectionTEXT(q, true);
}
#endif

void main() {
  int kind = int(uint(gl_InstanceIndex) >> 24u);
  uint own = uint(gl_InstanceIndex) & 0xffffffu;
  int k = gl_VertexIndex % 6;
  vec2 c = vec2(k == 2 || k == 3 || k == 5 ? 1.0 : -1.0, k == 1 || k == 4 || k == 5 ? 1.0 : -1.0);
  v_across = c;
  v_color = vec4(0.0);
  v_facing = vec4(0.0);
  v_at = vec3(0.0);
  float t = frame.weather.z;
  float dt = clamp(frame.wind.w, 0.0, 0.1);
  vec3 eye = frame.eye.xyz;
  vec3 r = hash3(own * 7u + uint(kind) * 1000003u);
  vec3 r2 = hash3(own * 7u + uint(kind) * 1000003u + 3u);
  vec3 box = BOX[kind];
  // A pixel's width a metre away.
  float pixel = 2.0 * frame.inv_proj[1][1] / frame.screen.y;
  vec3 ahead = eye + frame.view_dir.xyz * box * vec3(0.72, 0.5, 0.72);
  if (kind == FALLS_SPLASH) {
#ifndef RAY_QUERY
    gone();
    return;
#else
    // Each stands somewhere new every time it's over.
    int splash = int(own) / SPLASH_DROPS;
    int drop = int(own) % SPLASH_DROPS;
    vec3 a = hash3(uint(splash) * 13u + 5u);
    float every = SPLASH_LASTS * 1.25;
    float turn = t / every + a.x;
    float since = fract(turn) * every;
    if (since > SPLASH_LASTS) {
      gone();
      return;
    }
    vec3 b = hash3(uint(splash) * 13u + uint(int(floor(turn)) & 0xffff) * 7919u + 11u);
    vec2 xz = (b.xz * 2.0 - 1.0) * box.xz;
    xz = mod(xz - ahead.xz + box.xz, box.xz * 2.0) - box.xz + ahead.xz;
    vec3 from = vec3(xz.x, eye.y + 18.0, xz.y);
    vec4 there = frame.view_proj * vec4(xz.x, eye.y - 2.0, xz.y, 1.0);
    if (there.w < -14.0) {
      gone();
      return;
    }
    float down = reach_of(from, vec3(0.0, -1.0, 0.0), 80.0);
    if (down >= 80.0) {
      gone();
      return;
    }
    vec3 at = from - vec3(0.0, down, 0.0);
    // The river's face is over what the ray found in it.
    at.y = max(at.y, frame.weather.w);
    vec3 e = hash3(own * 31u + uint(int(floor(turn)) & 0xffff) * 104729u);
    float round_it = 6.2831853 * e.x;
    float hard = 0.6 + 0.8 * b.y;
    vec3 thrown = vec3(cos(round_it) * 0.55, 0.9 + 0.9 * e.y, sin(round_it) * 0.55) * hard;
    vec3 p = at + thrown * since + vec3(0.0, -4.9 * since * since + 0.004, 0.0);
    float open = max(dt * frame.passing.w, 0.004);
    vec3 moved = (thrown - vec3(0.0, 9.8 * since, 0.0)) * open - frame.passing.xyz * frame.passing.w;
    float away = length(p - eye);
    float wide = 0.0007 + 0.0008 * e.z;
    float strength = 1.0;
    vec3 to = (p - eye) / max(away, 1e-3);
    vec3 along = moved - to * dot(moved, to);
    float crown = drop == 0 ? 1.0 : 0.0;
    if (drop == 0) {
      // Where it struck, a crown of water for a moment.
      wide = 0.012 + 0.11 * since;
      p = at + vec3(0.0, wide * 0.5, 0.0);
      along = vec3(0.0, 1e-4, 0.0);
      strength = 0.3 * smoothstep(0.13, 0.0, since);
    }
    float longest = length(along);
    vec3 dir = longest > 1e-5 ? along / longest : vec3(0.0, 1.0, 0.0);
    vec3 side = normalize(cross(dir, to));
    // A droplet smaller than a pixel is as faint as it's small, both ways.
    float drawn = max(wide, away * pixel * 0.75);
    strength *= wide * (wide + 0.5 * longest) / (drawn * (drawn + 0.5 * longest));
    v_at = p;
    v_facing = vec4(crown, e.x, 0.0, float(kind));
    v_color = vec4(vec3(1.0), clamp(strength, 0.0, 1.0) * 0.7 * smoothstep(0.25, 0.7, away) * smoothstep(15.0, 9.0, away));
    gl_Position = frame.view_proj * vec4(p + side * c.x * drawn + dir * c.y * (drawn + 0.5 * longest), 1.0);
    return;
#endif
  }
  // Its size in millimetres: many small, few big.
  float d = kind <= FALLS_RAIN_FAR ? 1.0 + 2.6 * r2.x * r2.x : (kind <= FALLS_SNOW_FAR ? 4.0 + 13.0 * r2.x * r2.x * r2.x : 0.0);
  float drift;
  vec3 way = fallen(kind, r, d, t, drift);
  vec3 p = (r2.zyx * 2.0 - 1.0) * box + way;
  p = mod(p - ahead + box, box * 2.0) - box + ahead;
  // Where it was last frame, by the air there then.
  vec3 before = p - way + fallen(kind, r, d, t - dt, drift);
  vec3 off = drift * eddies(p, t);
  vec3 fell = p + off - before - drift * eddies(before, t - dt);
  // It thins out toward the box's sides, so none shows where one ends.
  vec3 edge = 1.0 - abs(p - ahead) / box;
  float thin = smoothstep(0.0, 0.25, min(edge.x, min(edge.y, edge.z)));
  p += off;
  // A flake goes with the air the camera stirs, a drop hardly.
  float light = kind <= FALLS_RAIN_FAR ? 0.12 : (kind <= FALLS_SNOW_FAR ? 1.0 : 0.8);
  vec3 speed = frame.passing.xyz / max(dt, 1e-3);
  vec3 stir = light * stirred(p, eye, speed);
  fell += stir - light * stirred(p - fell, eye - frame.passing.xyz, speed);
  p += stir;
  float away = length(p - eye);
  vec3 to = (p - eye) / max(away, 1e-3);
  if (dot(to, frame.view_dir.xyz) < 0.2 || p.y < frame.weather.w) {
    gone();
    return;
  }
#ifdef RAY_QUERY
  if (kind <= FALLS_SNOW_FAR) {
    // Back up the way it came, to the open sky.
    vec3 up = normalize(-fell + vec3(0.0, 1e-4, 0.0));
    if (reach_of(p, up, 60.0) < 60.0) {
      gone();
      return;
    }
  } else if (reach_of(p, vec3(0.0, -1.0, 0.0), LEAVES_UNDER) >= LEAVES_UNDER) {
    gone();
    return;
  }
#endif
  v_at = p;
  if (kind >= FALLS_LEAF) {
    // Tumbling about a way of its own.
    vec3 axis = normalize(r2 * 2.0 - 1.0 + vec3(0.01));
    float angle = t * (1.6 + 3.2 * r2.y) + 6.2831853 * r2.z;
    float big = kind == FALLS_LEAF ? 0.024 + 0.018 * r2.x : 0.0065 + 0.003 * r2.x;
    vec3 local = vec3(c.x, 0.0, c.y * 0.62) * big;
    vec3 flat_n = vec3(0.0, 1.0, 0.0);
    float ca = cos(angle);
    float sa = sin(angle);
    vec3 placed = local * ca + cross(axis, local) * sa + axis * dot(axis, local) * (1.0 - ca);
    vec3 n = flat_n * ca + cross(axis, flat_n) * sa + axis * dot(axis, flat_n) * (1.0 - ca);
    // Curled a little across.
    vec3 color = kind == FALLS_LEAF ? mix(mix(LEAF_GOLD, LEAF_ORANGE, smoothstep(0.2, 0.6, r.x)), mix(LEAF_RED, LEAF_BROWN, r.z), smoothstep(0.62, 0.85, r.x)) : mix(PETAL_DEEP, PETAL_PALE, r.x);
    // Less of it than a pixel shows as less of it.
    float drawn = max(big, away * pixel * 0.8);
    placed *= drawn / big;
    v_facing = vec4(n, float(kind));
    v_color = vec4(color, thin * smoothstep(0.3, 0.8, away) * (big * big) / (drawn * drawn));
    vec3 smear = (fell - frame.passing.xyz) * frame.passing.w;
    // Drawn out along its way by the end that trails.
    float trails = dot(placed, smear) < 0.0 ? 1.0 : 0.0;
    float longer = length(smear);
    v_color.a *= big / (big + 0.35 * longer);
    gl_Position = frame.view_proj * vec4(p + placed - smear * trails, 1.0);
    return;
  }
  bool rain = kind <= FALLS_RAIN_FAR;
  bool afar = kind == FALLS_RAIN_FAR || kind == FALLS_SNOW_FAR;
  // Its stroke: how it moved past the camera while the shutter was open.
  // Snow's is short, so a flake stays a flake however fast it's passed.
  vec3 stroke = (fell - frame.passing.xyz) * frame.passing.w * (rain ? 1.0 : 0.22);
  vec3 seen = stroke - to * dot(stroke, to) * clamp(1.0 - 0.02 / away, 0.0, 1.0);
  float longest = length(seen);
  vec3 dir = longest > 1e-5 ? seen / longest : vec3(0.0, 1.0, 0.0);
  vec3 side = normalize(cross(dir, to));
  float half_wide = d * 0.0005;
  // Nearer than the lens is focused it's a soft disc, wider the nearer.
  float blurred = LENS_WIDE * max(1.0 - away / LENS_FOCUS, 0.0) * smoothstep(5.0, 1.2, away);
  float soft = half_wide + blurred;
  float drawn = max(soft, away * pixel * (rain ? 0.55 : 0.75));
  // It hides what's behind it only for the part of the time it's there.
  float there = clamp(half_wide * 2.0 / (half_wide * 2.0 + longest), 0.0, 1.0);
  float hides = (half_wide / drawn) * (rain ? clamp(there * 9.0, 0.0, 0.62) : clamp(there * 5.0, 0.0, 1.0));
  // Those far off stand for all there are out there.
  hides *= afar ? (rain ? 2.4 : 3.2) * smoothstep(6.0, 12.0, away) : 1.0;
  // Curtains of it, thick and thin, pass by.
  vec2 blown = p.xz - frame.blown.xy * 0.6;
  hides *= 0.45 + 1.1 * weather_noise(blown * 0.07);
  // A flake's how much out of focus, how far round it's turned and which it
  // is, for its shape.
  v_facing = vec4(rain ? dir : vec3(blurred / soft, t * (1.1 + 2.6 * r2.y) * (r.z < 0.5 ? -1.0 : 1.0) + 6.2831853 * r2.z, longest > 2.0 * drawn ? -1.0 : r.y), float(kind));
  // A drop at the end of one's nose is gone before it's seen.
  float seen_from = rain ? smoothstep(0.8, 2.2, away) : smoothstep(0.2, 0.7, away);
  v_color = vec4(rain ? vec3(1.0) : SNOW, clamp(hides * thin, 0.0, 1.0) * seen_from);
  gl_Position = frame.view_proj * vec4(p - stroke * 0.5 + side * c.x * drawn + dir * c.y * (drawn + 0.5 * longest), 1.0);
}
