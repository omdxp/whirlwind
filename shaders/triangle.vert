#version 450
layout(location = 0) in vec2 pos;
layout(location = 1) in vec3 color;
layout(location = 0) out vec3 v_color;
layout(push_constant) uniform Push {
  mat4 transform;
} push;
void main() {
  v_color = color;
  gl_Position = push.transform * vec4(pos, 0.0, 1.0);
}
