// The sky seen along direction `d`, and the light reaching a surface from
// all of it. With the atmosphere on, the sky is what the camera sees of
// Earth's air this frame, gathered by `sky_view.comp` per unit of sunlight
// above it, lit by that sunlight; otherwise a gradient from the zenith
// down to the horizon and the ground below it. Either way, the sun's disk
// on top, in its light as it reaches the ground.

#include "atmosphere.glsl"

layout(std430, set = 0, binding = 10) readonly buffer SkyViewTable {
  vec4 sky_view_table[];
};

// The sky gathered along `d` this frame, per unit of sunlight above the
// air, with in w the share of the ground's light the air lets through
// along it, blended between its four nearest texels, round the horizon
// wrapping.
vec4 atmosphere_texel(vec3 d) {
  vec2 uv = sky_view_uv(d);
  vec2 p = uv * vec2(SKY_VIEW_W, SKY_VIEW_H) - 0.5;
  p.y = clamp(p.y, 0.0, float(SKY_VIEW_H - 1u));
  vec2 base = floor(p);
  vec2 f = p - base;
  uint x0 = uint(mod(base.x, float(SKY_VIEW_W)));
  uint x1 = (x0 + 1u) % SKY_VIEW_W;
  uint y0 = uint(base.y);
  uint y1 = min(y0 + 1u, SKY_VIEW_H - 1u);
  vec4 top = mix(sky_view_table[y0 * SKY_VIEW_W + x0], sky_view_table[y0 * SKY_VIEW_W + x1], f.x);
  vec4 bottom = mix(sky_view_table[y1 * SKY_VIEW_W + x0], sky_view_table[y1 * SKY_VIEW_W + x1], f.x);
  return mix(top, bottom, f.y);
}

// The sky gathered along `d`, lit by the sun above the air.
vec3 atmosphere_sky(vec3 d) {
  return atmosphere_texel(d).rgb * frame.atmosphere.rgb;
}

// The sun's disk along `d`, in its light as it reaches the ground.
vec3 sun_disk(vec3 d) {
  vec3 to_sun = normalize(-frame.light_dir.xyz);
  float s = max(dot(d, to_sun), 0.0);
  return frame.light_color.rgb * pow(s, 900.0) * 25.0;
}

// The sky's light falling on a surface facing up, and the ground's, lit
// by the sun and that sky: worked out once a frame by `sky_ambient.comp`
// and kept after the sky's own texels.
vec3 atmosphere_above() {
  return sky_view_table[SKY_VIEW_W * SKY_VIEW_H].rgb * frame.atmosphere.rgb;
}

vec3 atmosphere_ground() {
  return sky_view_table[SKY_VIEW_W * SKY_VIEW_H + 1u].rgb * frame.atmosphere.rgb;
}

// The sky's own light along `d`, without the sun's disk: what a path
// traced from a surface meets, the sun's light reaching it by rays sent to
// the sun instead.
vec3 sky_light(vec3 d) {
  if (frame.atmosphere.w > 0.5) {
    // Below the horizon, the haze in front of the ground and as much of
    // the ground's own light as gets through it: little close to the
    // horizon, where the ground is kilometres off, so the two meet
    // without an edge.
    vec4 seen = atmosphere_texel(d);
    return seen.rgb * frame.atmosphere.rgb + atmosphere_ground() * seen.a;
  }
  vec3 c;
  if (d.y >= 0.0) {
    c = mix(frame.horizon.rgb, frame.zenith.rgb, pow(d.y, 0.45));
  } else {
    c = mix(frame.horizon.rgb, frame.ground.rgb, pow(-d.y, 0.35));
  }
  // The glow round the sun.
  vec3 to_sun = normalize(-frame.light_dir.xyz);
  float s = max(dot(d, to_sun), 0.0);
  return c + frame.light_color.rgb * pow(s, 12.0) * 0.12;
}

// The sky along `d` with the sun's disk, which the ground hides from the
// atmosphere's sky.
vec3 sky_color(vec3 d) {
  vec3 c = sky_light(d);
  if (frame.atmosphere.w <= 0.5 || d.y >= 0.0) {
    c += sun_disk(d);
  }
  return c;
}

// The light arriving at a surface facing `n` from the whole sky and
// ground around it, without the sun's own disk.
vec3 sky_irradiance(vec3 n) {
  if (frame.atmosphere.w > 0.5) {
    // The sky above and the ground below, as much of each as `n` faces.
    return mix(atmosphere_ground(), atmosphere_above(), n.y * 0.5 + 0.5);
  }
  vec3 above = mix(frame.horizon.rgb, frame.zenith.rgb, 0.55);
  return mix(frame.ground.rgb, above, n.y * 0.5 + 0.5);
}
