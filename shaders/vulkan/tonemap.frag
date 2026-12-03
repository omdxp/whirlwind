#version 450
#extension GL_GOOGLE_include_directive : require
// The world, drawn in linear light, to what the window shows.
layout(location = 0) in vec2 v_uv;
layout(set = 0, binding = 0) uniform sampler2D scene;
layout(location = 0) out vec4 frag;

#include "tonemap.glsl"

void main() {
  frag = vec4(to_display(max(texture(scene, v_uv).rgb, vec3(0.0))), 1.0);
}
