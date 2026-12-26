// Light probes: a grid of them round the camera, each holding the light
// arriving at it from every direction as first-order spherical harmonics,
// kept in four small volume textures, one texel a probe, the grid
// wrapping round in them: the constant term with, in alpha, whether the
// probe holds light, then the y, z and x terms, each weighted by that
// alpha, the y term's alpha saying whether the probe was captured at all
// (one found inside something was, but holds none). Filtering then
// blends the probes round a point, and how much of them is which.
layout(set = 0, binding = 7) uniform sampler3D probe_sh[4];

// The light the probes round `p` gather onto a surface there facing `n`,
// over pi: what a white surface would give back. A probe inside
// something gives its share to those round it that hold light; one not
// captured yet gives `sky`, so light eases over rather than changing at
// an edge.
vec3 probes_light(vec3 p, vec3 n, vec3 sky) {
  float spacing = frame.gi_params.x;
  vec3 uvw = ((p + n * 0.3 * spacing) / spacing + 0.5) / vec3(frame.gi_grid.xyz);
  vec4 c0 = texture(probe_sh[0], uvw);
  vec4 c1 = texture(probe_sh[1], uvw);
  vec3 c2 = texture(probe_sh[2], uvw).rgb;
  vec3 c3 = texture(probe_sh[3], uvw).rgb;
  vec3 e = c0.rgb * 0.282095 + (c1.rgb * n.y + c2 * n.z + c3 * n.x) * (0.488603 * 2.0 / 3.0);
  float lit = clamp(c0.a, 0.0, 1.0);
  float captured = clamp(c1.a, 0.0, 1.0);
  // Past the grid's edge the nearest probes hold the light where they are,
  // not here: the sky takes over, fading in across the last cells.
  vec3 cell = 1.0 / vec3(frame.gi_grid.xyz);
  vec3 out_by = max(max(cell * 0.5 - uvw, uvw - (1.0 - cell * 0.5)), vec3(0.0)) / cell;
  captured *= 1.0 - smoothstep(0.0, 1.5, max(out_by.x, max(out_by.y, out_by.z)));
  vec3 held = lit > 1e-3 ? max(e, vec3(0.0)) / lit : sky;
  return held * captured + sky * (1.0 - captured);
}
