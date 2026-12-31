#version 450
#extension GL_GOOGLE_include_directive : require
// variant: MASKED
// A mesh vertex as one cascade's shadow map sees it from the light; only
// its depth is kept. The cascade's view is pushed; the instance gives the
// model matrix. Built MASKED, it passes on its texture coordinates and its
// copy's cutoff and base alpha, for `shadow_masked.frag` to cut by.
layout(location = 0) in vec3 pos;
#ifdef MASKED
layout(location = 2) in vec2 uv;
layout(location = 0) out vec2 v_uv;
layout(location = 1) flat out vec2 v_cut;
#endif

#include "instances.glsl"
#ifdef MASKED
#include "frame.glsl"
#include "weather.glsl"
#include "season.glsl"
#endif

layout(push_constant) uniform Push {
  mat4 light_vp;
} pc;

void main() {
#ifdef MASKED
  v_uv = uv;
  vec4 params = instances[gl_InstanceIndex].params;
  v_cut = vec2(mod(floor(params.w * 0.5), 256.0) / 255.0, abs(instances[gl_InstanceIndex].base.a) < 0.5 ? 0.0 : 1.0);
#endif
  gl_Position = pc.light_vp * instances[gl_InstanceIndex].model * vec4(pos, 1.0);
  // The light's projection maps depth to 0..1; halved toward the middle,
  // a caster between the light and the cascade's near plane still casts
  // rather than being clipped. Shading reads it back the same way.
  gl_Position.z = 0.5 * (gl_Position.z + gl_Position.w);
#ifdef MASKED
  if (abs(instances[gl_InstanceIndex].emissive.w - 10.0) < 0.5 && leaf_fallen(instances[gl_InstanceIndex].look, uv)) {
    gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
  }
#endif
}
