#version 450
#extension GL_GOOGLE_include_directive : require
// The world, drawn in linear light, to what the window shows: a little of
// the bloom mixed in, scaled by the exposure the frame's brightness set or
// the camera's own, darkened toward the corners as a lens does, graded,
// then tone mapped.
layout(location = 0) in vec2 v_uv;
layout(set = 0, binding = 0) uniform sampler2D scene;
layout(set = 0, binding = 1) uniform sampler2D bloom;
layout(std430, set = 0, binding = 2) readonly buffer Exposure {
  float exposure;
  float average;
} state;
// The sun's flare, half the frame's size, where there's any.
layout(set = 0, binding = 3) uniform sampler2D flare;
layout(location = 0) out vec4 frag;

layout(push_constant) uniform Push {
  // How much of the bloom is mixed in; the camera's exposure, or 0 for the
  // one the frame's brightness sets; and the tangent of half the view's
  // width and height, for the light falling off toward the corners, or 0
  // for none.
  float strength;
  float manual;
  float tan_x;
  float tan_y;
  // The grade: what dark and bright parts are multiplied by, the contrast
  // about middle grey and the saturation, 1 leaving either as it is.
  vec4 shadows_contrast;
  vec4 highlights_saturation;
  // 1 to add the flare; how much water is on the lens, from 0 to 1, and
  // the seconds it's been running.
  vec4 flared;
  // How much of the signal the picture's sent by is lost, from 0 to 1, and
  // the seconds.
  vec4 signal;
} pc;

#include "tonemap.glsl"
#include "wet_lens.glsl"
#include "signal.glsl"

// What a meter takes for middle grey.
const float MIDDLE = 0.18;
const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);

vec3 graded(vec3 light) {
  float stops = log2(max(dot(light, LUMA), 1e-5) / MIDDLE);
  light *= mix(pc.shadows_contrast.rgb, pc.highlights_saturation.rgb, smoothstep(-3.0, 2.0, stops));
  float luma = dot(light, LUMA);
  light = max(mix(vec3(luma), light, pc.highlights_saturation.w), vec3(0.0));
  // Contrast by brightness alone, so no colour shifts.
  return light * exp2(stops * (pc.shadows_contrast.w - 1.0));
}

// The scene at `uv`, its colours parted by a failing signal.
vec3 sent(vec2 uv, float burst) {
  vec3 c = texture(scene, uv).rgb;
  if (burst > 0.0) {
    c.r = texture(scene, uv + vec2(0.006 * burst, 0.0)).r;
    c.b = texture(scene, uv - vec2(0.006 * burst, 0.0)).b;
  }
  return c;
}

void main() {
  vec2 seen = v_uv;
  float burst = 0.0;
  if (pc.signal.x > 0.0) {
    burst = signal_burst(pc.signal.x, pc.signal.y);
    seen = signal_slip(seen, burst, pc.signal.y);
  }
  if (pc.flared.y > 0.0) {
    vec2 size = vec2(textureSize(scene, 0));
    seen = clamp(seen + wet_lens(seen, size.x / size.y, pc.flared.z, pc.flared.y), 0.0, 1.0);
  }
  vec3 light = mix(max(sent(seen, burst), vec3(0.0)), texture(bloom, seen).rgb, pc.strength);
  if (pc.flared.x > 0.0) {
    light += texture(flare, v_uv).rgb;
  }
  float exposure = pc.manual > 0.0 ? pc.manual : (state.exposure > 0.0 ? state.exposure : 1.0);
  // A lens lets through less light off its axis, as the fourth power of
  // the cosine of the angle off it.
  vec2 off = (v_uv * 2.0 - 1.0) * vec2(pc.tan_x, pc.tan_y);
  float cos_sq = 1.0 / (1.0 + dot(off, off));
  vec3 shown = to_display(graded(light * exposure * cos_sq * cos_sq));
  if (pc.signal.x > 0.0) {
    shown = signal_snow(shown, v_uv, vec2(textureSize(scene, 0)), pc.signal.x, burst, pc.signal.y);
  }
  frag = vec4(shown, 1.0);
}
