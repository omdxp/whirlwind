#version 450
#extension GL_GOOGLE_include_directive : require
// How far the surface at this pixel was on screen last frame, in texture
// coordinates, for anti-aliasing to find it in the history; the alpha
// marks the pixel as one that moved on its own rather than with the
// camera. Kept as the step from here, small, rather than where it was:
// half floats hold that to a pixel's width, and history fetched a pixel
// off, held within the noisy colours round it, is noise again.
layout(location = 0) in vec4 v_was;

#include "frame.glsl"

layout(location = 0) out vec4 frag;

void main() {
  vec2 was = v_was.xy / v_was.w;
  vec2 was_uv = vec2(was.x * 0.5 + 0.5, 0.5 - was.y * 0.5);
  vec2 here = gl_FragCoord.xy / frame.screen.xy;
  frag = vec4(was_uv - here, 0.0, 1.0);
}
