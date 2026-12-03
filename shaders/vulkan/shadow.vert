#version 450
#extension GL_GOOGLE_include_directive : require
// A mesh vertex as one cascade's shadow map sees it from the light; only
// its depth is kept. The cascade's view is pushed; the instance gives the
// model matrix.
layout(location = 0) in vec3 pos;

#include "instances.glsl"

layout(push_constant) uniform Push {
  mat4 light_vp;
} pc;

void main() {
  gl_Position = pc.light_vp * instances[gl_InstanceIndex].model * vec4(pos, 1.0);
  // The light's projection maps depth to 0..1; halved toward the middle,
  // a caster between the light and the cascade's near plane still casts
  // rather than being clipped. Shading reads it back the same way.
  gl_Position.z = 0.5 * (gl_Position.z + gl_Position.w);
}
