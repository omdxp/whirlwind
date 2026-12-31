#version 450
#extension GL_GOOGLE_include_directive : require
// The world as drawn so far, kept for the water drawn over it to show
// through: its light, and in alpha how far along the view it is.
#include "frame.glsl"
layout(set = 1, binding = 7) uniform sampler2D world;
layout(set = 1, binding = 8) uniform sampler2D depth;
layout(location = 0) out vec4 frag;

void main() {
  ivec2 p = ivec2(gl_FragCoord.xy);
  float d = texelFetch(depth, p, 0).r;
  float near = frame.screen.z;
  float far = frame.screen.w;
  frag = vec4(min(texelFetch(world, p, 0).rgb, vec3(3.0e4)), min(near * far / max(far - d * (far - near), 1e-6), 6.0e4));
}
