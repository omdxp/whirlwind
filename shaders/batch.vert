#version 450
// Sprites, rectangles and text from the sprite batcher.
layout(location = 0) in vec2 pos;
layout(location = 1) in vec2 uv;
layout(location = 2) in vec4 color;
layout(location = 0) out vec2 v_uv;
layout(location = 1) out vec4 v_color;
layout(push_constant) uniform Push {
  mat4 projection;
} push;
void main() {
  v_uv = uv;
  v_color = color;
  gl_Position = push.projection * vec4(pos, 0.0, 1.0);
}
