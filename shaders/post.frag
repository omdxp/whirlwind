#version 450
// The frame's final step: the drawn scene, copied as it is. Effects that
// work on the whole frame go here.
layout(location = 0) in vec2 v_uv;
layout(set = 0, binding = 0) uniform sampler2D scene;
layout(location = 0) out vec4 frag;
void main() {
  frag = texture(scene, v_uv);
}
