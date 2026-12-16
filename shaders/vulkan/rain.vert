#version 450
#extension GL_GOOGLE_include_directive : require
// A streak of rain: drop `gl_InstanceIndex` of many filling a box round the
// camera, falling and wrapping round inside it so the camera never leaves
// the rain, drawn as a thin quad stretched along its fall and turned to
// face the camera. Where each is comes from its number and the time alone.
layout(location = 0) out float v_fade;

#include "frame.glsl"

// The box's half size, in metres, how fast drops fall, metres a second,
// and how long a streak looks, metres.
const vec3 RAIN_BOX = vec3(14.0, 10.0, 14.0);
const float RAIN_FALL = 9.0;
const float RAIN_STREAK = 0.45;

vec3 hash3(uint n) {
  uvec3 v = uvec3(n, n * 747796405u + 2891336453u, n * 1664525u + 1013904223u);
  v = v * 1664525u + 1013904223u;
  v.x += v.y * v.z;
  v.y += v.z * v.x;
  v.z += v.x * v.y;
  v ^= v >> 16u;
  return vec3(v) * (1.0 / 4294967295.0);
}

void main() {
  vec3 r = hash3(uint(gl_InstanceIndex));
  float t = frame.weather.z;
  vec3 eye = frame.eye.xyz;
  // Placed in the box, falling, wrapped round about the camera.
  vec3 p = (r * 2.0 - 1.0) * RAIN_BOX;
  p.y -= t * RAIN_FALL * (0.85 + 0.3 * r.x);
  p = mod(p - eye + RAIN_BOX, RAIN_BOX * 2.0) - RAIN_BOX + eye;
  vec3 fall = vec3(0.0, -1.0, 0.0);
  vec3 side = normalize(cross(fall, p - eye)) * 0.008;
  // Two triangles: the corner from the vertex's number.
  int k = gl_VertexIndex;
  float along = (k == 1 || k == 2 || k == 4) ? 1.0 : 0.0;
  float across = (k == 2 || k == 4 || k == 5) ? 1.0 : -1.0;
  vec3 at = p + fall * (along * RAIN_STREAK) + side * across;
  // Drops passing right by the camera would cover the frame: they fade
  // out within a few metres.
  v_fade = (1.0 - along) * smoothstep(1.0, 3.0, length(p - eye));
  gl_Position = frame.view_proj * vec4(at, 1.0);
}
