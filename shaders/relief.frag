#version 450
#extension GL_GOOGLE_include_directive : require
// A map in relief: the ray through each pixel followed over the grid of
// `world/relief`'s picture to the ground or to what stands on it, and from
// there to the sun. The world's edges are cut down like a model's.
#include "relief.glsl"
layout(location = 0) in vec2 v_at;
layout(set = 0, binding = 0) uniform sampler2D tex;
layout(location = 0) out vec4 frag;

const int SQUARE = 16;
const int PAVED = 1;
const int BUILT = 2;
const int NEEDLES = 3;
const int LEAVES = 4;
const int WATER = 5;
// Metres of earth left under the lowest of it.
const float UNDER = 26.0;
const vec3 GOLD = vec3(1.0, 0.72, 0.28);

ivec2 size = ivec2(push.sizes.xy);

float height_16(vec2 bytes) {
  return (floor(bytes.x * 255.0 + 0.5) * 256.0 + floor(bytes.y * 255.0 + 0.5)) / 65535.0 * push.sizes.w;
}

ivec2 inside(ivec2 c) {
  return clamp(c, ivec2(0), size - 1);
}

// A cell's ground, and how far what's there stands over it.
vec2 heights(ivec2 c) {
  vec4 h = texelFetch(tex, inside(c) + ivec2(size.x, 0), 0);
  return vec2(height_16(h.xy) + push.sizes.z, height_16(h.zw));
}

int kind_of(ivec2 c) {
  return 255 - int(texelFetch(tex, inside(c), 0).a * 255.0 + 0.5);
}

vec3 color_of(ivec2 c) {
  return pow(texelFetch(tex, inside(c), 0).rgb, vec3(2.2));
}

// What the ground or a roof is at `p`, `y` up: its colour and 1, or 0s for turf. It's
// whatever there's most of just round there, so the edge between two runs
// straight on through the corners of the cells it goes by.
vec4 paving_at(vec2 p, float y) {
  ivec2 c = ivec2(floor(p));
  vec4 of[9];
  float near[9];
  for (int k = 0; k < 9; k++) {
    ivec2 at = c + ivec2(k % 3, k / 3) - 1;
    vec2 off = vec2(at) + 0.5 - p;
    int kind = kind_of(at);
    vec2 h = heights(at);
    bool level = kind == BUILT && abs(h.x + h.y - y) < 1.2;
    of[k] = kind == PAVED || level ? vec4(color_of(at), 1.0) : vec4(0.0);
    near[k] = kind == PAVED || kind == 0 || level ? exp(-1.1 * dot(off, off)) : 0.0;
  }
  vec4 sum = vec4(0.0);
  float all = 1e-20;
  for (int k = 0; k < 9; k++) {
    float like = 0.0;
    for (int j = 0; j < 9; j++) {
      vec4 d = of[j] - of[k];
      like += near[j] * exp(-60.0 * dot(d, d));
    }
    float w = near[k] * pow(like, 14.0);
    sum += of[k] * w;
    all += w;
  }
  return sum / all;
}

float highest(ivec2 c) {
  return height_16(texelFetch(tex, ivec2(c.x / SQUARE, size.y + c.y / SQUARE), 0).xy) + push.sizes.z;
}

// The ground at `p`, in cells, between the middles of the four round it.
float ground_at(vec2 p) {
  vec2 q = p - 0.5;
  ivec2 c = ivec2(floor(q));
  vec2 f = q - vec2(c);
  return mix(
    mix(heights(c).x, heights(c + ivec2(1, 0)).x, f.x),
    mix(heights(c + ivec2(0, 1)).x, heights(c + ivec2(1, 1)).x, f.x),
    f.y
  );
}

// How what stands in cell `c` slopes there, a roof or a tree, going by its
// neighbours that are part of the same.
vec2 top_slope(ivec2 c, float top) {
  const float SAME = 2.6;
  vec2 s = vec2(0.0);
  for (int k = 0; k < 2; k++) {
    ivec2 way = k == 0 ? ivec2(1, 0) : ivec2(0, 1);
    vec2 a = heights(c + way);
    vec2 b = heights(c - way);
    float up = a.x + a.y - top;
    float down = top - b.x - b.y;
    bool ahead = a.y > 0.0 && abs(up) < SAME;
    bool behind = b.y > 0.0 && abs(down) < SAME;
    s[k] = ahead && behind ? (up + down) * 0.5 : (ahead ? up : (behind ? down : 0.0));
  }
  return s;
}

// The top of what stands in cell `c` at `p`, going straight between the
// middles of the cells round there that are part of the same, so a roof's one
// slope and not a step to a cell.
float top_at(vec2 p, ivec2 c, float top, vec2 slope) {
  const float SAME = 2.6;
  vec2 q = p - 0.5;
  ivec2 b = ivec2(floor(q));
  vec2 f = q - vec2(b);
  float own = top + dot(slope, p - vec2(c) - 0.5);
  float h[4];
  for (int k = 0; k < 4; k++) {
    vec2 a = heights(b + ivec2(k & 1, k >> 1));
    h[k] = a.y > 0.0 && abs(a.x + a.y - top) < SAME ? a.x + a.y : own;
  }
  return mix(mix(h[0], h[1], f.x), mix(h[2], h[3], f.x), f.y);
}

// Which way the wall round cell `c` faces at height `y`: away from what's as
// high round it, the way it runs and not the steps its cells make.
vec3 wall_way(ivec2 c, float y, vec3 stepped) {
  vec2 sum = vec2(0.0);
  for (int j = -3; j <= 3; j++) {
    for (int i = -3; i <= 3; i++) {
      vec2 h = heights(c + ivec2(i, j));
      if (h.y > 0.0 && h.x + h.y > y) {
        sum -= vec2(i, j) * exp(-0.18 * float(i * i + j * j));
      }
    }
  }
  float far = length(sum);
  if (far < 0.5) {
    return stepped;
  }
  return normalize(vec3(sum.x, 0.0, sum.y) / far + stepped * 0.15);
}

// The tops of the trees in cell `c` and the eight round it, for `crown_at`
// to go between: where there's no tree, as far under the ground as this one
// comes over it, so its crown comes down round to the ground at its edge.
void crowns(ivec2 c, vec2 own, out float v[9]) {
  for (int k = 0; k < 9; k++) {
    ivec2 at = c + ivec2(k % 3, k / 3) - 1;
    vec2 h = heights(at);
    int kind = kind_of(at);
    v[k] = kind == NEEDLES || kind == LEAVES ? h.x + h.y : (kind == BUILT ? own.x + own.y : h.x - own.y);
  }
}

// How high the crown is at `f` of the way across its cell.
float crown_at(vec2 f, float v[9]) {
  vec2 q = f + 0.5;
  ivec2 b = ivec2(floor(q));
  vec2 s = q - vec2(b);
  int k = b.y * 3 + b.x;
  return mix(mix(v[k], v[min(k + 1, 8)], s.x), mix(v[min(k + 3, 8)], v[min(k + 4, 8)], s.x), s.y);
}

struct Hit {
  bool found;
  float t;
  ivec2 cell;
  // Which way what was hit faces, and whether that's a wall, or an edge of
  // the world.
  vec3 way;
  bool wall;
  bool edge;
};

// The first thing along `from` + t * `dir`, both in cells across and metres
// up, `t` no further than `far`.
Hit follow(vec3 from, vec3 dir, float far, int most) {
  Hit h = Hit(false, far, ivec2(0), vec3(0.0, 1.0, 0.0), false, false);
  vec3 safe = mix(dir, vec3(1e-6), lessThan(abs(dir), vec3(1e-6)));
  vec3 lo = vec3(0.0, push.sizes.z - UNDER, 0.0);
  vec3 hi = vec3(push.sizes.x, push.sizes.z + push.sizes.w, push.sizes.y);
  vec3 a = (lo - from) / safe;
  vec3 b = (hi - from) / safe;
  vec3 enter = min(a, b);
  vec3 leave = max(a, b);
  float t = max(max(enter.x, enter.z), max(enter.y, 0.0));
  float end = min(min(leave.x, leave.z), min(leave.y, far));
  if (t >= end) {
    return h;
  }
  // Into the side of the world, where it's cut.
  if (t > 0.0 && t > enter.y) {
    vec3 p = from + dir * (t + 1e-4);
    vec2 g = heights(ivec2(floor(p.xz)));
    if (p.y < g.x) {
      h.found = true;
      h.t = t;
      h.cell = inside(ivec2(floor(p.xz)));
      h.edge = true;
      h.way = enter.x > enter.z ? vec3(-sign(dir.x), 0.0, 0.0) : vec3(0.0, 0.0, -sign(dir.z));
      return h;
    }
  }
  vec3 last = vec3(0.0, 1.0, 0.0);
  for (int i = 0; i < most && t < end; i++) {
    vec3 p = from + dir * (t + 1e-4);
    ivec2 c = inside(ivec2(floor(p.xz)));
    // Over the whole of a square, it goes on to its far side.
    ivec2 sq = c / SQUARE;
    vec2 far_side = (vec2(sq) + step(vec2(0.0), dir.xz)) * float(SQUARE);
    vec2 to_side = (far_side - from.xz) / safe.xz;
    float past = min(min(to_side.x, to_side.y), end);
    float least = min(p.y, from.y + dir.y * past);
    if (least > highest(c)) {
      t = max(past, t + 1e-3);
      last = to_side.x < to_side.y ? vec3(-sign(dir.x), 0.0, 0.0) : vec3(0.0, 0.0, -sign(dir.z));
      continue;
    }
    vec2 next = (vec2(c) + step(vec2(0.0), dir.xz) - from.xz) / safe.xz;
    float t1 = min(min(next.x, next.y), end);
    vec3 q = from + dir * t1;
    vec2 now = heights(c);
    int kind = now.y > 0.0 ? kind_of(c) : 0;
    if (kind == NEEDLES || kind == LEAVES) {
      float v[9];
      crowns(c, now, v);
      const int STEPS = 5;
      float before = 1.0;
      for (int s = 0; s <= STEPS; s++) {
        float at = mix(t, t1, float(s) / float(STEPS));
        vec3 r = from + dir * at;
        vec2 f = clamp(r.xz - vec2(c), 0.001, 0.999);
        float over = r.y - max(crown_at(f, v), now.x - 0.2);
        if (over <= 0.0) {
          h.found = true;
          h.t = s == 0 ? t : mix(at - (t1 - t) / float(STEPS), at, before / (before - over));
          h.cell = c;
          vec2 e = clamp((from + dir * h.t).xz - vec2(c), 0.101, 0.899);
          vec2 slope = vec2(
            crown_at(e + vec2(0.1, 0.0), v) - crown_at(e - vec2(0.1, 0.0), v),
            crown_at(e + vec2(0.0, 0.1), v) - crown_at(e - vec2(0.0, 0.1), v)
          ) / 0.2;
          // Rounder than its cells have it.
          slope = mix(slope, vec2(v[5] - v[3], v[7] - v[1]) * 0.5, 0.65);
          h.way = normalize(vec3(-slope.x, push.world.z, -slope.y));
          return h;
        }
        before = over;
      }
    } else if (now.y > 0.0) {
      float top = now.x + now.y;
      vec2 slope = top_slope(c, top);
      float over0 = p.y - top_at(p.xz, c, top, slope);
      float over1 = q.y - top_at(q.xz, c, top, slope);
      // A step no higher than this is only where one of its cells meets the
      // next.
      const float LIP = 0.45;
      if (over0 <= 0.0 && over0 > -LIP && last.y == 0.0) {
        h.found = true;
        h.t = t;
        h.cell = c;
        h.way = normalize(vec3(-slope.x, push.world.z, -slope.y));
        return h;
      }
      if (over0 <= 0.0) {
        h.found = true;
        h.t = t;
        h.cell = c;
        h.way = last;
        h.wall = true;
        return h;
      }
      if (over1 <= 0.0) {
        h.found = true;
        h.t = mix(t, t1, over0 / (over0 - over1));
        h.cell = c;
        h.way = normalize(vec3(-slope.x, push.world.z, -slope.y));
        return h;
      }
    } else {
      float over0 = p.y - ground_at(p.xz);
      float over1 = q.y - ground_at(q.xz);
      if (over0 <= 0.0 || over1 <= 0.0) {
        h.found = true;
        h.t = over0 <= 0.0 ? t : mix(t, t1, over0 / (over0 - over1));
        h.cell = c;
        vec2 at = (from + dir * h.t).xz;
        h.way = normalize(vec3(
          ground_at(at - vec2(1.0, 0.0)) - ground_at(at + vec2(1.0, 0.0)),
          2.0 * push.world.z,
          ground_at(at - vec2(0.0, 1.0)) - ground_at(at + vec2(0.0, 1.0))
        ));
        return h;
      }
    }
    last = next.x < next.y ? vec3(-sign(dir.x), 0.0, 0.0) : vec3(0.0, 0.0, -sign(dir.z));
    t = max(t1, t + 1e-4);
  }
  return h;
}

float hash(vec2 p) {
  vec3 q = fract(vec3(p.xyx) * 0.1031);
  q += dot(q, q.yzx + 33.33);
  return fract((q.x + q.y) * q.z);
}

float noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = p - i;
  f = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
    mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x),
    f.y
  );
}

// How much of the sky what's at `p` sees between what stands round it.
float open_to_sky(vec3 p) {
  float shut = 0.0;
  for (int k = 0; k < 8; k++) {
    float a = float(k) * 0.7853982 + 0.3;
    float out_by = k % 2 == 0 ? 2.5 : 6.0;
    vec2 h = heights(ivec2(floor(p.xz + vec2(cos(a), sin(a)) * out_by)));
    shut += clamp((h.x + h.y - p.y) / (out_by * push.world.z) * 0.6, 0.0, 1.0);
  }
  return 1.0 - 0.75 * shut / 8.0;
}

// The colour of what's hit, linear, `wide` metres of it to a pixel, with the
// light it gives off itself added to `glows`.
vec3 made_of(Hit h, vec3 p, float wide, inout vec3 glows) {
  vec2 at = p.xz * push.world.z + push.world.xy;
  if (h.edge) {
    // Earth in its layers, turf over it, and a gilt edge.
    float deep = heights(h.cell).x - p.y;
    float band = noise(vec2(p.y * 0.35, (at.x + at.y) * 0.02)) * 0.6 + noise(vec2(p.y * 1.6, 3.0)) * 0.4;
    vec3 earth = mix(vec3(0.05, 0.036, 0.026), vec3(0.13, 0.095, 0.062), band);
    float rim = 1.0 - smoothstep(max(wide * 1.5, 0.8), max(wide * 2.5, 1.6), deep);
    glows += GOLD * rim * 0.5;
    return earth * (1.0 - smoothstep(0.0, UNDER * 2.5, deep) * 0.7);
  }
  int kind = kind_of(h.cell);
  float night = push.sun.w;
  float turned = push.look.y;
  float snow = smoothstep(push.look.x - 12.0, push.look.x + 25.0, p.y + (noise(at * 0.05) - 0.5) * 24.0) *
    smoothstep(0.45, 0.75, h.way.y);
  vec3 c = vec3(0.0);
  vec4 paving = vec4(0.0);
  if (kind == PAVED || kind == 0) {
    paving = paving_at(p.xz, p.y);
    kind = paving.a > 0.5 ? PAVED : 0;
  }
  if (kind == WATER) {
    c = vec3(0.012, 0.075, 0.10);
    snow = 0.0;
  } else if (kind == BUILT) {
    paving = h.wall ? vec4(0.0) : paving_at(p.xz, p.y);
    c = paving.a > 0.5 ? paving.rgb / paving.a : color_of(h.cell);
    if (h.wall) {
      // Plain, as a model's walls are, going darker to its foot; at night
      // the lamps in the streets light that instead.
      float up = clamp((p.y - heights(h.cell).x) / 9.0, 0.0, 1.0);
      c = mix(c, vec3(0.40, 0.355, 0.295), 0.75) * mix(0.8, 1.0, up);
      glows += vec3(1.0, 0.55, 0.2) * night * 0.3 * (1.0 - up) * (1.0 - up);
    }
  } else if (kind == NEEDLES) {
    c = mix(vec3(0.012, 0.034, 0.014), vec3(0.03, 0.062, 0.022), noise(at * 0.3));
    snow *= 0.75;
  } else if (kind == LEAVES) {
    float which = noise(at * 0.17);
    vec3 green = mix(vec3(0.05, 0.10, 0.02), vec3(0.08, 0.13, 0.03), which);
    vec3 gold = mix(vec3(0.42, 0.17, 0.03), vec3(0.34, 0.07, 0.03), which);
    // Bare where there's snow down in the valley.
    c = mix(mix(green, gold, turned), vec3(0.085, 0.066, 0.052), smoothstep(20.0, -20.0, push.look.x));
    snow *= 0.6;
  } else if (kind == PAVED) {
    c = paving.rgb / paving.a * 0.9;
    // Cleared, so a map still shows the way.
    snow *= 0.35;
  } else {
    // Meadow, thinner higher up, and bare rock where it's steep.
    float patches = noise(at * 0.02) * 0.6 + noise(at * 0.11) * 0.4;
    vec3 meadow = mix(vec3(0.045, 0.085, 0.022), vec3(0.10, 0.115, 0.04), patches);
    meadow = mix(meadow, meadow * vec3(1.7, 1.15, 0.7), turned * 0.6);
    vec3 rock = mix(vec3(0.10, 0.095, 0.09), vec3(0.19, 0.18, 0.165), noise(at * 0.07 + p.y * 0.05));
    c = mix(rock, meadow, smoothstep(0.62, 0.84, h.way.y + (patches - 0.5) * 0.16));
  }
  c = mix(c, vec3(0.42, 0.45, 0.50), snow);
  // Lines every ten metres up, every fifth of them stronger.
  if ((kind == 0 || kind == PAVED) && h.way.y < 0.9995) {
    float steep = length(h.way.xz) / max(h.way.y, 0.05);
    float line = 0.0;
    for (int k = 0; k < 2; k++) {
      float every = k == 0 ? 10.0 : 50.0;
      float off = abs(fract(p.y / every + 0.5) - 0.5) * every / max(steep, 0.02);
      line = max(line, (k == 0 ? 0.16 : 0.4) * (1.0 - smoothstep(wide * 0.6, wide * 1.7, off)));
    }
    c = mix(c, GOLD * 0.55, line * smoothstep(0.07, 0.2, steep));
  }
  return c;
}

// What's seen through `at`, `wide` how much of the view's height one pixel
// takes: its colour as it's shown, and how much of it is there.
vec4 seen(vec2 at, float tall) {
  vec3 up = cross(push.right.xyz, push.forward.xyz);
  vec3 way = push.forward.xyz + push.right.xyz * (at.x * push.eye.w * push.right.w) + up * (at.y * push.eye.w);
  way = normalize(way);
  // From here on across is in cells.
  float cell = push.world.z;
  vec3 from = vec3((push.eye.x - push.world.x) / cell, push.eye.y, (push.eye.z - push.world.y) / cell);
  vec3 dir = vec3(way.x / cell, way.y, way.z / cell);
  Hit h = follow(from, dir, 1e6, 700);
  if (!h.found) {
    return vec4(0.0);
  }
  vec3 p = from + dir * h.t;
  float wide = h.t * push.eye.w * tall;
  vec3 glows = vec3(0.0);
  vec3 c = made_of(h, p, wide, glows);
  int kind = h.edge ? 0 : kind_of(h.cell);
  float night = push.sun.w;
  vec3 sun = normalize(push.sun.xyz);
  vec3 way_out = h.wall ? wall_way(h.cell, p.y, h.way) : h.way;
  if (kind == WATER && !h.edge) {
    vec2 q = p.xz * cell;
    float t = push.world.w;
    vec2 ripple = vec2(
      noise(q * 0.35 + vec2(t * 0.5, t * 0.2)) - noise(q * 0.35 + vec2(7.0 - t * 0.3, t * 0.4)),
      noise(q * 0.35 + vec2(3.0, t * 0.5)) - noise(q * 0.35 + vec2(t * 0.4, 9.0))
    );
    way_out = normalize(vec3(ripple.x * 0.16, 1.0, ripple.y * 0.16));
  }
  float faces = max(dot(way_out, sun), 0.0);
  float lit = 0.0;
  if (faces > 0.0) {
    vec3 out_of = p + vec3(h.way.x / cell, h.way.y, h.way.z / cell) * 0.3 + vec3(0.0, h.wall ? 0.05 : 0.3, 0.0);
    lit = follow(out_of, vec3(sun.x / cell, sun.y, sun.z / cell), 1e6, 160).found ? 0.0 : 1.0;
  }
  float sky_seen = h.edge ? 0.5 : open_to_sky(p + vec3(0.0, 0.2, 0.0));
  float low = 1.0 - smoothstep(0.05, 0.5, sun.y);
  vec3 sunlight = mix(mix(vec3(3.1, 2.75, 2.3), vec3(3.4, 1.9, 0.95), low), vec3(0.28, 0.36, 0.55), night);
  vec3 skylight = mix(vec3(0.62, 0.78, 1.0), vec3(0.10, 0.13, 0.22), night);
  vec3 light = sunlight * faces * lit + skylight * sky_seen * (0.55 + 0.45 * way_out.y) +
    vec3(0.16, 0.13, 0.10) * (1.0 - night) * (1.0 - way_out.y);
  vec3 out_color = c * light + glows;
  if (kind == WATER && !h.edge) {
    vec3 back = reflect(way, way_out);
    float grazing = 0.03 + 0.97 * pow(1.0 - max(dot(-way, way_out), 0.0), 5.0);
    out_color += skylight * (0.35 + 0.65 * grazing) * 0.3;
    out_color += sunlight * lit * pow(max(dot(back, sun), 0.0), 220.0) * 0.6;
  }
  // Tones kept as on paper, and out as it's shown.
  out_color = out_color * 1.2;
  out_color = out_color * (1.0 + out_color * 0.05) / (1.0 + out_color * 0.95);
  return vec4(pow(clamp(out_color, 0.0, 1.0), vec3(1.0 / 2.2)), 1.0);
}

void main() {
  vec2 a_pixel = vec2(abs(dFdx(v_at.x)), abs(dFdy(v_at.y)));
  float there = push.look.z;
  if (push.forward.w > 0.5) {
    float out_by = length(v_at);
    there *= 1.0 - smoothstep(1.0 - 2.0 * a_pixel.y, 1.0, out_by);
    if (out_by > 1.0) {
      discard;
    }
  }
  int side = max(int(push.look.w), 1);
  vec4 sum = vec4(0.0);
  for (int y = 0; y < side; y++) {
    for (int x = 0; x < side; x++) {
      vec2 off = (vec2(x, y) + 0.5) / float(side) - 0.5;
      vec4 s = seen(v_at + off * a_pixel, a_pixel.y);
      sum += vec4(s.rgb * s.a, s.a);
    }
  }
  if (sum.a <= 0.0) {
    discard;
  }
  frag = vec4(sum.rgb / sum.a, sum.a / float(side * side) * there);
}
