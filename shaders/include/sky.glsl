// The sky seen along direction `d`, and the light reaching a surface from
// all of it. With the atmosphere on, the sky is what the camera sees of
// Earth's air this frame, gathered by `sky_view.comp` per unit of sunlight
// above it, lit by that sunlight, with its clouds when there are any, as
// `sky_clouds.comp` puts them in front of it; otherwise a gradient from
// the zenith down to the horizon and the ground below it. Either way, the
// sun's disk on top, in its light as it reaches the ground, less what the
// clouds take out.

#include "atmosphere.glsl"

layout(std430, set = 0, binding = 10) readonly buffer SkyViewTable {
  vec4 sky_view_table[];
};

bool clouds_on() {
  return frame.atmosphere.w > 0.5 && frame.clouds.w > 0.5;
}

// The texel along `d` of the sky table starting at `at`, blended between
// its four nearest, round the horizon wrapping.
vec4 sky_table_texel(uint at, vec3 d) {
  vec2 uv = sky_view_uv(d);
  vec2 p = uv * vec2(SKY_VIEW_W, SKY_VIEW_H) - 0.5;
  p.y = clamp(p.y, 0.0, float(SKY_VIEW_H - 1u));
  vec2 base = floor(p);
  vec2 f = p - base;
  uint x0 = uint(mod(base.x, float(SKY_VIEW_W)));
  uint x1 = (x0 + 1u) % SKY_VIEW_W;
  uint y0 = uint(base.y);
  uint y1 = min(y0 + 1u, SKY_VIEW_H - 1u);
  vec4 top = mix(sky_view_table[at + y0 * SKY_VIEW_W + x0], sky_view_table[at + y0 * SKY_VIEW_W + x1], f.x);
  vec4 bottom = mix(sky_view_table[at + y1 * SKY_VIEW_W + x0], sky_view_table[at + y1 * SKY_VIEW_W + x1], f.x);
  return mix(top, bottom, f.y);
}

// The sky gathered along `d` this frame, without its clouds, per unit of
// sunlight above the air, with in w the share of the ground's light the air
// lets through along it.
vec4 atmosphere_texel(vec3 d) {
  return sky_table_texel(0u, d);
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

// The sky's own light along `d` with nothing in front of it, without the
// sun's disk.
vec3 clear_sky_light(vec3 d) {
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

// The sky's own light along `d`, its clouds in front, without the sun's
// disk: what a surface reflects, the sun's light reaching it its own
// way.
vec3 sky_light(vec3 d) {
  if (clouds_on() && d.y >= 0.0) {
    return sky_table_texel(SKY_CLOUDY_AT, d).rgb * frame.atmosphere.rgb;
  }
  return clear_sky_light(d);
}

// The sky's light along `d` a surface of roughness `rough` reflects: the
// sky, clouds and ground blurred over a cone as roughness grows, so a rough
// surface doesn't mirror the clouds. Without the atmosphere, the sky's
// gradient is smooth enough as it is.
vec3 sky_light_rough(vec3 d, float rough) {
  vec3 sharp = sky_light(d);
  if (frame.atmosphere.w <= 0.5) {
    return sharp;
  }
  vec2 p = sky_view_uv(d) * vec2(SKY_BLUR_W, SKY_BLUR_H) - 0.5;
  p.y = clamp(p.y, 0.0, float(SKY_BLUR_H - 1u));
  vec2 base = floor(p);
  vec2 f = p - base;
  uint x0 = uint(mod(base.x, float(SKY_BLUR_W)));
  uint x1 = (x0 + 1u) % SKY_BLUR_W;
  uint y0 = uint(base.y);
  uint y1 = min(y0 + 1u, SKY_BLUR_H - 1u);
  vec3 top = mix(sky_view_table[SKY_BLUR_AT + y0 * SKY_BLUR_W + x0].rgb, sky_view_table[SKY_BLUR_AT + y0 * SKY_BLUR_W + x1].rgb, f.x);
  vec3 bottom = mix(sky_view_table[SKY_BLUR_AT + y1 * SKY_BLUR_W + x0].rgb, sky_view_table[SKY_BLUR_AT + y1 * SKY_BLUR_W + x1].rgb, f.x);
  vec3 blurred = mix(top, bottom, f.y) * frame.atmosphere.rgb;
  return mix(sharp, blurred, smoothstep(0.15, 0.5, rough));
}

// How much of what's behind the clouds along `d` gets through them.
float clouds_through(vec3 d) {
  if (clouds_on() && d.y >= 0.0) {
    return sky_table_texel(SKY_CLOUDY_AT, d).a;
  }
  return 1.0;
}

// How much of the sun's light the clouds let through to `world`.
float cloud_shadow(vec3 world) {
  if (!clouds_on()) {
    return 1.0;
  }
  vec2 xz = (world.xz - frame.eye.xz) / 1000.0 + frame.clouds.yz;
  vec2 p = (xz - cloud_shadow_corner(frame.clouds.yz)) / CLOUD_SHADOW_KM * float(CLOUD_SHADOW_SIZE) - 0.5;
  p = clamp(p, vec2(0.0), vec2(float(CLOUD_SHADOW_SIZE - 1u)));
  uvec2 a = uvec2(floor(p));
  uvec2 b = min(a + 1u, uvec2(CLOUD_SHADOW_SIZE - 1u));
  vec2 f = p - vec2(a);
  float s00 = sky_view_table[SKY_SHADOW_AT + a.y * CLOUD_SHADOW_SIZE + a.x].r;
  float s10 = sky_view_table[SKY_SHADOW_AT + a.y * CLOUD_SHADOW_SIZE + b.x].r;
  float s01 = sky_view_table[SKY_SHADOW_AT + b.y * CLOUD_SHADOW_SIZE + a.x].r;
  float s11 = sky_view_table[SKY_SHADOW_AT + b.y * CLOUD_SHADOW_SIZE + b.x].r;
  return mix(mix(s00, s10, f.x), mix(s01, s11, f.x), f.y);
}

// The sky along `d` with the sun's disk, which the ground hides from the
// atmosphere's sky and the clouds dim.
vec3 sky_color(vec3 d) {
  vec3 c = sky_light(d);
  if (frame.atmosphere.w <= 0.5 || d.y >= 0.0) {
    c += sun_disk(d) * clouds_through(d);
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
