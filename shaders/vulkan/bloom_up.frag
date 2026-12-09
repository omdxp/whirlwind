#version 450
// One step up the bloom chain: the level below, blurred by a three by
// three tent and stretched to this level's size, added onto what this
// level already holds, so each level ends with its own light and every
// wider glow below it.
layout(location = 0) in vec2 v_uv;
layout(set = 0, binding = 0) uniform sampler2D src;
layout(location = 0) out vec4 frag;

layout(push_constant) uniform Push {
  // A pixel of the level read, in its texture coordinates.
  vec2 texel;
  vec2 pad;
} pc;

vec3 at(float x, float y) {
  return texture(src, v_uv + pc.texel * vec2(x, y)).rgb;
}

void main() {
  vec3 sum = at(0.0, 0.0) * 4.0 +
    (at(-1.0, 0.0) + at(1.0, 0.0) + at(0.0, -1.0) + at(0.0, 1.0)) * 2.0 +
    at(-1.0, -1.0) + at(1.0, -1.0) + at(-1.0, 1.0) + at(1.0, 1.0);
  frag = vec4(sum / 16.0, 1.0);
}
