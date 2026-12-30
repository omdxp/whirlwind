#version 450
// The picture an upscaler built, kept with this frame's depth in its alpha
// as one less it, as anti-aliasing keeps its own, for next frame's
// surfaces to find what they reflect on screen.
layout(location = 0) in vec2 v_uv;

layout(set = 0, binding = 0) uniform sampler2D built;
layout(set = 0, binding = 1) uniform sampler2D depth;

layout(push_constant) uniform Push {
  mat4 reproject;
  // x and y how far the camera was nudged this frame, in clip space.
  vec4 params;
} pc;

layout(location = 0) out vec4 frag;

void main() {
  ivec2 size = textureSize(depth, 0);
  vec2 uv = gl_FragCoord.xy / vec2(textureSize(built, 0));
  uv += vec2(pc.params.x * 0.5, -pc.params.y * 0.5);
  ivec2 p = clamp(ivec2(uv * vec2(size)), ivec2(0), size - 1);
  vec3 c = max(texelFetch(built, ivec2(gl_FragCoord.xy), 0).rgb, vec3(0.0));
  frag = vec4(c, 1.0 - texelFetch(depth, p, 0).r);
}
