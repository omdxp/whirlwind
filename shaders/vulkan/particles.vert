#version 450
// Pulls the quads the compute pass wrote, six vertices each: a small
// square around each particle, in pixels with the top row at 0.
struct Quad {
  vec4 pos;
  vec4 color;
};

layout(std430, set = 0, binding = 1) readonly buffer Quads { Quad quads[]; };

layout(push_constant) uniform Push {
  vec2 size;
  float dt;
  float time;
  uint count;
} pc;

layout(location = 0) out vec4 v_color;

void main() {
  uint q = uint(gl_VertexIndex) / 6u;
  uint k = uint(gl_VertexIndex) % 6u;
  vec2 corner = vec2(k >= 1u && k <= 3u ? 1.0 : 0.0, k >= 2u && k <= 4u ? 1.0 : 0.0);
  vec2 pixel = quads[q].pos.xy + (corner - 0.5) * 3.0;
  gl_Position = vec4(pixel.x / pc.size.x * 2.0 - 1.0, 1.0 - pixel.y / pc.size.y * 2.0, 0.0, 1.0);
  v_color = quads[q].color;
}
