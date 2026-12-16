#version 450
#extension GL_GOOGLE_include_directive : require
// The path traced world, as the average of every path its pixel gathered,
// in linear light as the world is drawn.
layout(location = 0) in vec2 v_ndc;

layout(std430, set = 1, binding = 0) readonly buffer Gathered {
  vec4 gathered[];
};

layout(push_constant) uniform Push {
  // The frame's width and height in pixels.
  uvec4 info;
} pc;

layout(location = 0) out vec4 frag;

void main() {
  uvec2 pixel = min(uvec2(gl_FragCoord.xy), pc.info.xy - 1u);
  vec4 sum = gathered[pixel.y * pc.info.x + pixel.x];
  frag = vec4(sum.w > 0.0 ? sum.rgb / sum.w : vec3(0.0), 1.0);
}
