#version 450
#extension GL_GOOGLE_include_directive : require
// A drop of spray as a small quad facing the camera, drawn out along the
// way it flies.
#define RIVER_SET 2
#include "frame.glsl"
#include "river.glsl"
struct Drop {
  vec4 at;
  vec4 moves;
};
layout(std430, set = 2, binding = 6) readonly buffer Drops {
  Drop drops[];
};
layout(location = 0) out vec2 v_across;
layout(location = 1) out float v_fade;
layout(location = 2) flat out vec3 v_at;

void main() {
  Drop q = drops[gl_VertexIndex / 6];
  int k = gl_VertexIndex % 6;
  vec2 c = vec2(k == 2 || k == 3 || k == 5 ? 1.0 : -1.0, k == 1 || k == 4 || k == 5 ? 1.0 : -1.0);
  v_across = c;
  v_at = q.at.xyz;
  if (q.at.w <= 0.0) {
    v_fade = 0.0;
    gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
    return;
  }
  vec3 to = normalize(q.at.xyz - frame.eye.xyz);
  float speed = length(q.moves.xyz);
  vec3 along = q.moves.xyz - to * dot(q.moves.xyz, to);
  along = length(along) > 0.05 ? normalize(along) : normalize(cross(to, vec3(1.0, 0.0, 0.0)));
  vec3 side = normalize(cross(along, to));
  // Mist is wide and thin, drops small and sharp.
  float mist = 1.0 - smoothstep(0.003, 0.009, q.moves.w);
  float away = length(q.at.xyz - frame.eye.xyz);
  float wide = max(mix(q.moves.w * 0.45, 0.09, mist), away * 0.0006);
  float drawn_out = wide + mix(speed * 0.006, 0.0, mist);
  v_fade = mix(1.0, 0.022, mist) * smoothstep(0.0, 0.25, q.at.w) * smoothstep(0.15, 0.6, away) *
    min(1.0, mix(q.moves.w * 0.45, 0.09, mist) / (away * 0.0006));
  gl_Position = frame.view_proj * vec4(q.at.xyz + side * c.x * wide + along * c.y * drawn_out, 1.0);
}
