// Water on the lens: beads that land, stay a while and dry, and drops
// that run down in fits and starts leaving beads behind. Each bends what's
// seen through it as a small lens does, upside down.

vec3 lens_random(vec2 p) {
  vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
  q += dot(q, q.yxz + 33.33);
  return fract((q.xxy + q.yzz) * q.zyx);
}

// The bend of a drop `radius` across round `at`, seen at `p`: how far to
// look aside, and how much of the drop is there.
vec3 lens_drop(vec2 p, vec2 at, float radius) {
  vec2 d = (p - at) / radius;
  // Never quite round, and thin at its edge, where it bends less.
  float turn = atan(d.y, d.x);
  float edge = 1.0 + 0.16 * sin(turn * 2.0 + at.x * 91.0) + 0.09 * sin(turn * 3.0 + at.y * 57.0);
  float inside = 1.0 - smoothstep(0.1, 1.0, length(d) / edge);
  return vec3(-d * inside, inside);
}

vec3 lens_beads(vec2 p, float size, float seconds, float amount, float seed) {
  vec2 cell = floor(p / size);
  vec3 r = lens_random(cell + seed);
  // Each lands at a time of its own and is somewhere else the next.
  float lives = seconds * mix(0.10, 0.22, r.z) + r.x * 7.0;
  vec3 now = lens_random(cell + seed + floor(lives) * 17.0);
  float age = fract(lives);
  float held = smoothstep(0.0, 0.03, age) * (1.0 - smoothstep(0.5, 1.0, age));
  if (now.z > amount) {
    return vec3(0.0);
  }
  float radius = size * mix(0.12, 0.34, now.x * now.x) * sqrt(held);
  vec2 at = (cell + 0.36 + 0.28 * now.yx) * size;
  return radius > 0.0005 ? lens_drop(p, at, radius) : vec3(0.0);
}

vec3 lens_runs(vec2 p, float wide, float seconds, float amount, float seed) {
  float column = floor(p.x / wide);
  vec3 r = lens_random(vec2(column, seed));
  if (r.z > amount) {
    return vec3(0.0);
  }
  float time = seconds * mix(0.16, 0.3, r.x) + r.y * 9.0;
  float turn = fract(time);
  // It clings, then lets go: down in uneven steps.
  float down = turn + 0.07 * sin(turn * 25.0) * (1.0 - turn);
  vec3 lane = lens_random(vec2(column, seed + floor(time) * 13.0));
  float x = (column + 0.3 + 0.4 * lane.x) * wide;
  float sway = 0.05 * wide * sin(p.y * 23.0 + lane.y * 6.0);
  float head = down * 1.3 - 0.15;
  vec3 drop = lens_drop(p * vec2(1.0, 0.8), vec2(x + sway, head * 0.8), wide * 0.17);
  // What it leaves above it, drying.
  float above = head - p.y;
  if (above > 0.0 && above < 0.45) {
    float gap = wide * 0.24;
    float row = floor(p.y / gap);
    float left = lens_random(vec2(row, column + seed)).x;
    vec3 bead = lens_drop(p, vec2(x + sway, (row + 0.5) * gap), gap * mix(0.15, 0.34, left) * (1.0 - above / 0.45));
    drop = bead.z > drop.z ? bead : drop;
  }
  return drop;
}

// How far aside, in texture coordinates, `uv` is seen through what's on
// the lens, `aspect` the frame's width over its height, `amount` from 0,
// dry, to 1, just out of the water, its last fifth a sheet running off.
vec2 wet_lens(vec2 uv, float aspect, float seconds, float amount) {
  vec2 p = vec2(uv.x * aspect, uv.y);
  vec3 bend = lens_beads(p, 0.05, seconds, amount * 0.45, 3.0);
  vec3 more = lens_beads(p + 0.37, 0.11, seconds, amount * 0.55, 41.0);
  bend = more.z > bend.z ? more : bend;
  more = lens_runs(p, 0.17, seconds, amount * 0.8, 7.0);
  bend = more.z > bend.z ? more : bend;
  vec2 aside = bend.xy * 0.04;
  float sheet = smoothstep(0.8, 1.0, amount);
  aside += sheet * 0.013 * vec2(
    sin(p.y * 9.0 - seconds * 7.0 + 2.0 * sin(p.x * 11.0)),
    sin(p.x * 13.0 + 1.7 * sin(p.y * 6.0 - seconds * 9.0)));
  return aside * vec2(1.0 / aspect, 1.0);
}
