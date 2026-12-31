// Light probes: two grids of them round the camera, each probe holding the light
// arriving at it from every direction as first-order spherical harmonics,
// kept in four small volume textures, one texel a probe, the grids
// wrapping round in them: the constant term with, in alpha, whether the
// probe holds light, then the y, z and x terms, each weighted by that
// alpha, the y term's alpha saying whether the probe was captured at all
// (one found inside something was, but holds none). Filtering then
// blends the probes round a point, and how much of them is which.
#include "gi_levels.glsl"

layout(set = 0, binding = 7) uniform sampler3D probe_sh[4];

// What the probes round a point hold: the constant term, with how much of
// it is captured in w, and the linear ones by colour.
struct Held {
  vec4 all;
  vec3 r;
  vec3 g;
  vec3 b;
};

// What the probes of `level` round `p` hold, met a little way along
// `toward`. A probe inside something gives its share to those round it that
// hold light; where none does it's as though none were captured.
Held level_held(int level, vec3 p, vec3 toward) {
  float spacing = level_spacing(level, frame.gi_params.x);
  vec3 dims = vec3(frame.gi_grid.xyz);
  // They give way toward the box's sides: the grid wraps, so what's kept
  // for past them was captured across the box.
  vec3 cell = p / spacing - (floor(frame.eye.xyz / spacing) - vec3(frame.gi_grid.xyz / 2));
  vec3 inside = min(cell, dims - 1.0 - cell);
  float within = smoothstep(0.0, 1.5, min(inside.x, min(inside.y, inside.z)));
  if (within <= 0.0) {
    return Held(vec4(0.0), vec3(0.0), vec3(0.0), vec3(0.0));
  }
  vec3 at = p / spacing + toward * 0.3 + 0.5;
  float slices = dims.z + 2.0;
  vec3 uvw = vec3(at.xy / dims.xy, (float(level) * slices + 1.0 + mod(at.z, dims.z)) / (slices * float(PROBE_LEVELS)));
  // Plain reads: asked for by level, the same ones take a fifth longer to
  // shade a frame with.
  vec4 c0 = texture(probe_sh[0], uvw);
  vec4 c1 = texture(probe_sh[1], uvw);
  vec3 c2 = texture(probe_sh[2], uvw).rgb;
  vec3 c3 = texture(probe_sh[3], uvw).rgb;
  float lit = clamp(c0.a, 0.0, 1.0);
  float captured = lit > 1e-3 ? clamp(c1.a, 0.0, 1.0) * within : 0.0;
  float k = lit > 1e-3 ? 1.0 / lit : 0.0;
  Held h;
  h.all = vec4(c0.rgb * k, captured);
  h.r = vec3(c3.r, c1.r, c2.r) * k;
  h.g = vec3(c3.g, c1.g, c2.g) * k;
  h.b = vec3(c3.b, c1.b, c2.b) * k;
  return h;
}

// What the near probes round `p` hold, and where they've none the far ones.
Held probes_held(vec3 p, vec3 toward) {
  Held near = level_held(0, p, toward);
  if (near.all.w > 0.999) {
    return near;
  }
  Held far = level_held(1, p, toward);
  if (near.all.w <= 0.0) {
    return far;
  }
  float all = near.all.w + (1.0 - near.all.w) * far.all.w;
  float k = all > 1e-4 ? near.all.w / all : 1.0;
  return Held(vec4(mix(far.all.rgb, near.all.rgb, k), all), mix(far.r, near.r, k), mix(far.g, near.g, k), mix(far.b, near.b, k));
}

// The light what's `held` round a surface facing `n` gives it, over pi:
// what a white one would give back. What isn't captured yet gives `sky`, so
// light eases over rather than changing at an edge.
vec3 held_light(Held held, vec3 n, vec3 sky) {
  vec3 leans = vec3(dot(held.r, n), dot(held.g, n), dot(held.b, n));
  vec3 e = held.all.rgb * 0.282095 + leans * (0.488603 * 2.0 / 3.0);
  return mix(sky, max(e, vec3(0.0)), held.all.w);
}

vec3 probes_light(vec3 p, vec3 n, vec3 sky) {
  return held_light(probes_held(p, n), n, sky);
}

// What the probes hold, as light arriving from along each way: by colour,
// how bright it is the way it leans, in w how narrowly it's spread about
// that (a von Mises and Fisher lobe), and which way that is. First-order
// harmonics alone give a wall a quarter of what comes from straight
// overhead, which it never sees; a lobe gives it none.
struct Lobes {
  vec3 peak;
  vec3 narrow;
  vec3 r;
  vec3 g;
  vec3 b;
  float captured;
};

Lobes lobes_of(Held held) {
  vec3 all = max(held.all.rgb, vec3(1e-6));
  vec3 size = max(vec3(length(held.r), length(held.g), length(held.b)), vec3(1e-7));
  vec3 lean = min(size / (all * 1.7320508), vec3(0.95));
  vec3 narrow = max(lean * (3.0 - lean * lean) / (1.0 - lean * lean), vec3(1e-3));
  vec3 peak = all * 0.5641896 * narrow / (1.0 - exp(-2.0 * narrow));
  return Lobes(peak, narrow, held.r / size.r, held.g / size.g, held.b / size.b, held.all.w);
}

// The light arriving from along `dir`, `lobes` of it held by the probes.
vec3 lobes_along(Lobes lobes, vec3 dir) {
  vec3 facing = vec3(dot(lobes.r, dir), dot(lobes.g, dir), dot(lobes.b, dir));
  vec3 light = lobes.peak * exp(lobes.narrow * (facing - 1.0));
  return lobes.captured > 0.999 ? light : mix(sky_irradiance(dir), light, lobes.captured);
}
