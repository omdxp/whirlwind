#version 450
// The depth of a world drawn smaller than the window, at the window's
// size, for what's drawn over the picture once it's built up.
layout(location = 0) in vec2 v_uv;

layout(set = 0, binding = 0) uniform sampler2D depth;

layout(push_constant) uniform Push {
  mat4 reproject;
  // x and y how far the camera was nudged this frame, in clip space; z and
  // w the window's size.
  vec4 params;
} pc;

void main() {
  ivec2 size = textureSize(depth, 0);
  vec2 uv = gl_FragCoord.xy / pc.params.zw + vec2(pc.params.x * 0.5, -pc.params.y * 0.5);
  gl_FragDepth = texelFetch(depth, clamp(ivec2(uv * vec2(size)), ivec2(0), size - 1), 0).r;
}
