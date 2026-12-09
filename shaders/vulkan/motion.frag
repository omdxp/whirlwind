#version 450
// Where the surface at this pixel was on screen last frame, for
// anti-aliasing to find it in the history; the alpha marks the pixel as
// one that moved on its own rather than with the camera.
layout(location = 0) in vec4 v_was;

layout(location = 0) out vec4 frag;

void main() {
  vec2 was = v_was.xy / v_was.w;
  frag = vec4(was.x * 0.5 + 0.5, 0.5 - was.y * 0.5, 0.0, 1.0);
}
