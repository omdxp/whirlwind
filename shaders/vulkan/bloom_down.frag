#version 450
// One step down the bloom chain: the level above at half the size, each
// pixel a weighted average of thirteen reads around it, so a bright spot
// spreads smoothly as it shrinks. The first step from the frame itself
// weights each of its five groups by how dark it is, so a single bright
// pixel can't flicker into a large glow as it moves.
layout(location = 0) in vec2 v_uv;
layout(set = 0, binding = 0) uniform sampler2D src;
layout(location = 0) out vec4 frag;

layout(push_constant) uniform Push {
  // A pixel of the level read, in its texture coordinates, and 1 on the
  // first step.
  vec2 texel;
  float first;
  float pad;
} pc;

vec3 at(float x, float y) {
  return max(texture(src, v_uv + pc.texel * vec2(x, y)).rgb, vec3(0.0));
}

float weight(vec3 c) {
  return pc.first > 0.5 ? 1.0 / (1.0 + dot(c, vec3(0.2126, 0.7152, 0.0722))) : 1.0;
}

void main() {
  vec3 a = at(-2.0, 2.0), b = at(0.0, 2.0), c = at(2.0, 2.0);
  vec3 d = at(-2.0, 0.0), e = at(0.0, 0.0), f = at(2.0, 0.0);
  vec3 g = at(-2.0, -2.0), h = at(0.0, -2.0), i = at(2.0, -2.0);
  vec3 j = at(-1.0, 1.0), k = at(1.0, 1.0), l = at(-1.0, -1.0), m = at(1.0, -1.0);
  vec3 groups[5] = vec3[5](
    (j + k + l + m) * 0.25,
    (a + b + d + e) * 0.25,
    (b + c + e + f) * 0.25,
    (d + e + g + h) * 0.25,
    (e + f + h + i) * 0.25
  );
  float shares[5] = float[5](0.5, 0.125, 0.125, 0.125, 0.125);
  vec3 sum = vec3(0.0);
  float total = 0.0;
  for (int n = 0; n < 5; n++) {
    float w = shares[n] * weight(groups[n]);
    sum += groups[n] * w;
    total += w;
  }
  frag = vec4(sum / total, 1.0);
}
